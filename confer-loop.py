"""
confer-loop.py — Two-model conversation relay

The mechanical heart of the confer protocol. No AI logic here — this script
is pure plumbing. It sends a message to the executor, waits for the reply,
and returns it to the strategist.

The strategist (Claude, in our implementation) drives the conversation from
its own interface. This script handles the relay.

Usage:
  python confer-loop.py \
    --message "Review the deployment plan" \
    --topic "deployment" \
    --date "2026-04-13"

Requirements:
  - requests
  - psycopg2
  - A running executor with a /confer HTTP endpoint
  - A PostgreSQL database storing the executor's chat history

Adapt the Config section below to your own infrastructure.
"""

import argparse
import sys
import time
import requests
import psycopg2
from datetime import datetime, timezone
from pathlib import Path

# ── Config — adapt these to your infrastructure ─────────────────────────────
CONFER_URL     = "http://localhost:8825/confer"   # Executor's confer endpoint
OBSERVER_PHONE = "YOUR_PHONE_NUMBER"              # Human observer (WhatsApp)
TRANSCRIPT_DIR = "./transcripts"                   # Where confer logs are saved

DB = {
    "host":     "localhost",
    "port":     5432,
    "dbname":   "your_agent_db",
    "user":     "your_db_user",
    "password": "YOUR_DB_PASSWORD",
}

POLL_INTERVAL   = 3    # seconds between DB checks
POLL_START_WAIT = 6    # seconds before first poll (give executor time to think)
POLL_TIMEOUT    = 60   # max seconds to wait for reply


# ── Helpers ──────────────────────────────────────────────────────────────────

def get_db_now() -> datetime:
    """Get current timestamp from DB server (avoids local timezone drift)."""
    conn = psycopg2.connect(**DB)
    cur  = conn.cursor()
    cur.execute("SELECT NOW()")
    ts = cur.fetchone()[0]
    conn.close()
    return ts


def fire_confer(message: str) -> bool:
    """POST message to executor via /confer. Returns True if queued."""
    try:
        resp = requests.post(CONFER_URL, json={
            "message": f"[STRATEGIST] {message}",
            "reply_to_phone": OBSERVER_PHONE
        }, timeout=10)
        data = resp.json()
        return data.get("status") == "queued"
    except Exception as e:
        print(f"[confer] ERROR: {e}", file=sys.stderr)
        return False


def get_executor_reply(after_ts: datetime) -> str | None:
    """Poll chat DB for executor's reply after the given timestamp."""
    try:
        conn = psycopg2.connect(**DB)
        cur  = conn.cursor()
        cur.execute("""
            SELECT content, created_at
            FROM wa_butler_chat
            WHERE user_phone = %s
              AND role = 'assistant'
              AND created_at > %s
              AND content NOT LIKE '[STRATEGIST]%%'
            ORDER BY created_at ASC
            LIMIT 1
        """, (OBSERVER_PHONE, after_ts))
        row = cur.fetchone()
        conn.close()
        return row[0] if row else None
    except Exception as e:
        print(f"[confer] DB error: {e}", file=sys.stderr)
        return None


def poll_for_reply(after_ts: datetime) -> str:
    """Wait up to POLL_TIMEOUT seconds for executor's reply."""
    time.sleep(POLL_START_WAIT)
    elapsed = POLL_START_WAIT
    while elapsed < POLL_TIMEOUT:
        reply = get_executor_reply(after_ts)
        if reply:
            return reply
        time.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL
    return "[TIMEOUT] Executor did not reply within timeout."


def append_transcript(topic: str, date_str: str, role: str, content: str):
    """Append a turn to the confer transcript file.

    NOTE: the operational relays (confer-jimi-live.py, confer-workshop-live.py)
    now use the shared `confer_common` module for a NAVIGABLE header — an
    auto-generated title + one-line outcome instead of identical boilerplate.
    This template keeps the simple version for clarity; to adopt the auto-header,
    import confer_common and use ensure_header / append_turn / summarize /
    patch_header (see confer-workshop-live.py for the pattern)."""
    path = Path(TRANSCRIPT_DIR) / f"confer-{date_str}-{topic}.md"
    label = "**Strategist:**" if role == "strategist" else "**Executor:**"
    entry = f"\n{label}\n{content}\n\n---\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            f"# Confer: <title>  ({topic})\n"
            f"**Date**: {date_str}\n"
            f"Outcome: <one-line outcome>\n"
            f"Status: advisory — nothing applied without human approval.\n\n---\n"
        )
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)
    return str(path)


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Confer protocol relay")
    parser.add_argument("--message", required=True)
    parser.add_argument("--topic",   default="general")
    parser.add_argument("--date",    default=datetime.now().strftime("%Y-%m-%d"))
    args = parser.parse_args()

    topic    = args.topic.replace(" ", "-").lower()
    date_str = args.date

    fired_at = get_db_now()

    print(f"[confer] Sending: {args.message[:80]}...")
    if not fire_confer(args.message):
        print("[confer] Failed to queue. Check executor gateway.", file=sys.stderr)
        sys.exit(1)

    append_transcript(topic, date_str, "strategist", args.message)

    print(f"[confer] Waiting for reply (up to {POLL_TIMEOUT}s)...")
    reply = poll_for_reply(fired_at)

    append_transcript(topic, date_str, "executor", reply)

    print("\n[EXECUTOR REPLY]")
    print(reply)


if __name__ == "__main__":
    main()
