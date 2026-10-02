"""Scan candidate public files without printing any matching secret content."""
import argparse
import re
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PATTERNS=[re.compile(rb"sk-[A-Za-z0-9_-]{20,}"),re.compile(rb"github_pat_[A-Za-z0-9_]{30,}"),
          re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}"),re.compile(rb"fw_[A-Za-z0-9_-]{24,}"),
          re.compile(rb"AIza[A-Za-z0-9_-]{30,}")]
BLOCKED={".sqlite",".db",".gpx",".fit",".zip",".aiff",".wav",".mp4"}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--manifest",type=Path,help="One relative candidate file per line")
    args=parser.parse_args()
    if args.manifest:
        paths=[ROOT/x for x in args.manifest.read_text().splitlines() if x]
    else:
        tracked=subprocess.run(["git","ls-files","-z","--cached"],cwd=ROOT,capture_output=True)
        paths=[ROOT/x for x in tracked.stdout.decode().split("\0") if x] if tracked.returncode==0 else []
        paths=[p for p in paths if p.is_file()]
        if not paths:
            paths=[p for p in ROOT.rglob("*") if p.is_file() and not any(x in {"private","runtime",".venv","__pycache__",".git"} for x in p.relative_to(ROOT).parts) and p.name!="secrets.toml"]
    issues=[]
    for path in paths:
        rel=path.relative_to(ROOT)
        if path.suffix.lower() in BLOCKED or any(x in {"private","runtime"} for x in rel.parts) or path.name=="secrets.toml":
            issues.append(f"Private artifact type: {rel}");continue
        if path.suffix.lower() in {".png",".jpg",".jpeg"}:continue
        payload=path.read_bytes()
        # These fake credential strings are deliberate negative-test fixtures only.
        payload=payload.replace(b"sk-TEST_SENTINEL_000000000000000000",b"TEST_FIXTURE")
        if any(pattern.search(payload) for pattern in PATTERNS):issues.append(f"Credential pattern: {rel}")
    for issue in issues:print(issue)
    print(f"Scanned {len(paths)} candidate files; {len(issues)} issues. Matching values are never printed.")
    raise SystemExit(1 if issues else 0)

if __name__=="__main__":main()
