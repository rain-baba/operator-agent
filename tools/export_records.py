"""Copy run records from one or more agent folders into this repository, with secrets removed.

    python tools/export_records.py ..\\operator-agent ..\\..\\Downloads\\operator-agent

For each folder given: traces/*.jsonl and memory/*.json are copied into traces/ and memory/ here; logs/model_calls,
sessions, events and world_calls are appended into records/. Every token, secret and key is replaced by
[redacted]. state/ (SQLite with live tokens) and .env are never copied.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = re.compile(r'("[A-Za-z_]*(token|secret|key|authorization)[A-Za-z_]*"\s*:\s*")[^"]*(")', re.I)
INLINE = re.compile(r"(whsec_|swrelay\.v1\.|sk-or-|Bearer )[A-Za-z0-9+/=._-]+")


def clean(text: str) -> str:
    return INLINE.sub(r"\1[redacted]", SECRET.sub(r"\1[redacted]\3", text))


def main():
    sources = [Path(p).resolve() for p in sys.argv[1:]] or [ROOT]
    rec = ROOT / "records"
    rec.mkdir(exist_ok=True)
    for d in ("traces", "memory"):
        (ROOT / d).mkdir(exist_ok=True)
    merged = {n: [] for n in ("model_calls.jsonl", "sessions.jsonl", "events.jsonl", "world_calls.jsonl")}
    for src in sources:
        for d in ("traces", "memory"):
            for f in (src / d).glob("*"):
                (ROOT / d / f.name).write_text(clean(f.read_text(encoding="utf-8")), encoding="utf-8")
                print(f"copied {d}/{f.name} from {src.name}")
        for n in merged:
            p = src / "logs" / n
            if p.exists():
                merged[n].append(clean(p.read_text(encoding="utf-8")))
    for n, parts in merged.items():
        if parts:
            (rec / n).write_text("".join(x if x.endswith("\n") else x + "\n" for x in parts), encoding="utf-8")
            print(f"wrote records/{n}")


if __name__ == "__main__":
    main()
