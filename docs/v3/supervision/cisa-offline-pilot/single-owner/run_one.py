"""Process one pending job using the fixed candidate's CONNECT retry policy."""
import argparse
from pathlib import Path
import runpy
import sys

DIGEST = Path(__file__).resolve().parents[1] / "fixed-input" / "kev_digest.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    args = parser.parse_args()
    sys.argv = [str(DIGEST), "--db", args.db, "run",
                "--download-diagnostics", "--proxy-connect-retry"]
    runpy.run_path(str(DIGEST), run_name="__main__")


if __name__ == "__main__":
    main()
