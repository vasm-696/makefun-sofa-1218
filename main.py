"""Sofa Fluff Denial entry.

Copies the committed artwork to /output/entry.png so the pairwise
image judge can score it. The picture itself ships as a file in this
repository (entry.png next to this script); nothing is embedded as
base64 and nothing is fetched from the network at run time.
"""

import shutil
import struct
from pathlib import Path

# The gate: a whole PNG/JPEG, exactly 1024x1024, at most 1 MiB.
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_png(path: Path) -> None:
    """Fail loudly before copying if the artwork would miss the gate."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{path.name} is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit(f"{path.name} is not a PNG")
    # IHDR is the first chunk: width and height are big-endian uint32
    # at byte offsets 16 and 20.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED:
        raise SystemExit(f"{path.name} is {width}x{height}, want 1024x1024")


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    check_png(source)
    target = Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    print(f"wrote {target} ({target.stat().st_size} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
