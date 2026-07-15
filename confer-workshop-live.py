#!/usr/bin/env python3
"""
confer-workshop-live.py — confer relay against the Tangerine Workshop (C2W).

Strategist (Claude) drives; this script is plumbing: POST the message to the
Workshop's /chat SSE endpoint, read the streamed reply inline, write a dated
transcript with an auto-generated navigable header (shared confer_common).

Simpler than the Jimi relay (confer-jimi-live.py): the Workshop answers on the
SAME connection (SSE), so there's NO database poll, NO psycopg2, NO WhatsApp
phone-echo. Fire → read stream → transcript.

Usage:
  py confer-workshop-live.py --message-file F:\\path\\msg.txt --topic some-topic \\
     --working-dir F:\\Tangerine-Home\\System\\Code
  py confer-workshop-live.py --message "short inline" --topic quick --working-dir F:\\...

Gitignored? No — this file carries no secret (token + summariser key are read
from *.env at runtime), so it lives in the public heyi repo alongside
confer-loop.py. Only confer-jimi-live.py stays gitignored.
"""
import argparse
import json
import sys
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

# Line-buffer so a backgrounded run's log flushes as it happens (lesson #398).
try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
import confer_common as cc

# ── Config ──────────────────────────────────────────────────────────────────
CHAT_URL       = "http://localhost:8825/chat"
TRANSCRIPT_DIR = Path(r"F:\Tangerine-Home\System\Jimi-Sandbox\confer")
AUTH_ENV       = Path(r"F:\Tangerine-Home\System\Code\lib\auth.env")
LITELLM_ENV    = Path(r"F:\Tangerine-Home\System\Code\litellm\.env")
DEFAULT_WORKDIR = r"F:\Tangerine-Home\System\Code"

SUMMARY_URL   = "http://172.26.48.1:8807/chat/completions"
SUMMARY_MODEL = "jimi-model"

STREAM_TIMEOUT = 300   # Workshop coding turns can be long; per-read, generous.


def _read_env_val(path: Path, key: str) -> str:
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith(f"{key}="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def load_send_token() -> str:
    """GATEWAY_SYSTEM_TOKEN — /chat 401s without it (@require_send_token)."""
    return _read_env_val(AUTH_ENV, "GATEWAY_SYSTEM_TOKEN")


def load_litellm_key() -> str:
    return _read_env_val(LITELLM_ENV, "LITELLM_MASTER_KEY")


def fire_and_read(message: str, working_dir: str) -> str:
    """POST to /chat and assemble the streamed reply. Returns the reply text
    (or a '[...]' marker on failure)."""
    payload = json.dumps({
        "message": message,
        "working_dir": working_dir,
        "history": [],
    }).encode("utf-8")
    req = urllib.request.Request(
        CHAT_URL, data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {load_send_token()}",
        },
    )
    reply_parts: list[str] = []
    try:
        with urllib.request.urlopen(req, timeout=STREAM_TIMEOUT) as resp:
            for raw in resp:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line or line.startswith(":"):
                    continue                       # blank or ": keepalive"
                if not line.startswith("data:"):
                    continue
                try:
                    ev = json.loads(line[len("data:"):].strip())
                except json.JSONDecodeError:
                    continue
                kind = ev.get("event")
                if kind == "reply":
                    reply_parts.append(ev.get("text", ""))
                elif kind == "error":
                    return f"[ERROR from Workshop] {ev.get('text', 'unknown')}"
                elif kind == "done":
                    break
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode(errors="replace")[:300]
        except Exception:
            pass
        return f"[HTTPError {e.code}] {body}"
    except Exception as e:
        return f"[ERROR] {type(e).__name__}: {e}"

    return "\n".join(p for p in reply_parts if p).strip() or "[EMPTY] Workshop returned no reply text."


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description="Confer relay (Claude <-> Workshop)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", help="inline message text")
    g.add_argument("--message-file", help="path to a UTF-8 file holding the message")
    ap.add_argument("--topic", default="general")
    ap.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    ap.add_argument("--working-dir", default=DEFAULT_WORKDIR,
                    help=f"Workshop working directory (default {DEFAULT_WORKDIR})")
    ap.add_argument("--title", default=None, help="manual transcript title (skips auto-summary)")
    ap.add_argument("--outcome", default=None, help="manual one-line outcome (skips auto-summary)")
    args = ap.parse_args()

    message = (Path(args.message_file).read_text(encoding="utf-8")
               if args.message_file else args.message)
    topic    = args.topic.replace(" ", "-").lower()
    date_str = args.date

    tpath = cc.transcript_path(TRANSCRIPT_DIR, date_str, topic)
    cc.ensure_header(tpath, strategist="Claude", executor="Workshop",
                     date_str=date_str, topic=topic,
                     title=args.title, outcome=args.outcome)

    print(f"[confer-w] firing ({len(message)} chars) to Workshop, dir={args.working_dir} ...")
    cc.append_turn(tpath, "Claude", message)

    reply = fire_and_read(message, args.working_dir)
    cc.append_turn(tpath, "Workshop", reply)

    if not (args.title and args.outcome):
        title, outcome = cc.summarize(
            message, reply,
            endpoint=SUMMARY_URL, api_key=load_litellm_key(), model=SUMMARY_MODEL,
        )
        cc.patch_header(tpath, title=title, outcome=outcome)

    try:
        (TRANSCRIPT_DIR / "last-reply.txt").write_text(reply, encoding="utf-8")
    except Exception as e:
        print(f"[confer-w] could not write last-reply.txt: {e}", file=sys.stderr)

    print("\n=== WORKSHOP'S REPLY ===")
    print(reply)
    print(f"\n[transcript] {tpath}")


if __name__ == "__main__":
    main()
