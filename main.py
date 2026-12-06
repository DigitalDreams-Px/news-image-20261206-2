#!/usr/bin/env python3
"""news-image-20261206: writes the 6 December 2026 world-news front page.

The front page is drawn at runtime by gen_image.py (PIL, DejaVu fonts):
a newspaper front page with a masthead dated Sunday 6 December 2026,
lead story on the Fort Hood firing-squad execution, plus the China tunnel
fire, Pakistan mine attack, US F-16 down near Hormuz, Kyiv strike / MI6
casualty figure, Bolton sentencing and Waltz appointment, and a
markets/science strip. No image bytes are embedded in this file -- the
drawing code uses no network, no clock and no randomness, so the same
bytes are produced on every run.
"""
import os
import shutil
import subprocess
import sys

_GENERATED = "/tmp/news6.png"


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    generator = os.path.join(here, "gen_image.py")
    result = subprocess.run(
        [sys.executable, generator],
        cwd=here,
        capture_output=True,
        text=True,
    )
    sys.stdout.write(result.stdout)
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise SystemExit(result.returncode)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(_GENERATED, path)
    size = os.path.getsize(path)
    if size > 1048576:
        print(f"entry.png is {size} bytes (max 1048576)", file=sys.stderr)


if __name__ == "__main__":
    main()
