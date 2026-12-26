"""Copy this machine's run records into the repository, with secrets removed.

    python tools/export_records.py

Copies traces/ and memory/ as they are, and writes records/: model calls, session envelopes and events with every
token and secret replaced by [redacted]. state/ (SQLite with live tokens) and .env are never copied.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = re.compile(r'("[A-Za-z_]*(token|secret|key|authorization)[A-Za-z_]*"\s*:\s*")[^"]*(")', re.I)
INLINE = re.compile(r"(whsec_|swrelay\.v1\.|sk-or-)[A-Za-z0-9+/=._-]+")


def clean(text: str) -> str:
    return INLINE.sub(r"\1[redacted]", SECRET.sub(r"\1[redacted]\3", text))


def main():
    out = ROOT / "records"
    out.mkdir(exist_ok=True)
    for name in ("model_calls.jsonl", "sessions.jsonl", "events.jsonl", "world_calls.jsonl"):
        src = ROOT / "logs" / name
        if src.exists():
            (out / name).write_text(clean(src.read_text(encoding="utf-8")), encoding="utf-8")
            print("wrote records/" + name)
    for d in ("traces", "memory"):
        for f in (ROOT / d).glob("*"):
            f.write_text(clean(f.read_text(encoding="utf-8")), encoding="utf-8")
    print("cleaned traces/ and memory/")


if __name__ == "__main__":
    main()
