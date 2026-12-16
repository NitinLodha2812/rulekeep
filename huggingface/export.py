"""Copies the packaged data next to the dataset card for upload to Hugging Face."""

import shutil
from pathlib import Path

here = Path(__file__).parent
for version in ("v1", "v2"):
    src = here.parent / "rulekeep" / "data" / version
    dst = here / version
    dst.mkdir(exist_ok=True)
    for f in sorted(src.glob("*.jsonl")):
        shutil.copy(f, dst / f.name)
print(f"copied data to {here}")
