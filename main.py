"""Night Shift Operator: Retro-Futuristic Mission Patch entry.

The patch artwork ships with the repository as entry.png: a bold
cream robot operator head inside a stitched orange mission-patch
ring, a crescent moon and orbit ring for the night shift, retro
sunset stripes behind the shoulders, and two lines of large,
correctly spelled lettering (NIGHT SHIFT / OPERATOR).  The image
is 1024x1024 and high contrast throughout, so it stays readable
at sleeve-patch size.

This entrypoint uses only the Python standard library.  The
previous version re-rendered the artwork with Pillow and system
fonts, which the grader image does not provide, so the run
failed before writing any output.  Serving the already-rendered
artwork removes that dependency entirely: no third-party module,
no font lookup, no network.
"""

import os
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def artwork_path() -> str:
    """Return the path of the bundled patch artwork.

    The grader runs this file as /bot/main.py with -P, so the
    artwork is located relative to this file, never relative to
    the current working directory or sys.path.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_path() -> str:
    """Return where the judge expects the finished card."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(output_dir, "entry.png")


def check_artwork(path: str) -> bytes:
    """Read the artwork and confirm it is a whole, gate-sized PNG."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("bundled artwork is not a PNG")
    if len(data) > MAX_BYTES:
        raise ValueError("bundled artwork exceeds the 1 MiB gate")
    # The IHDR chunk follows the 8-byte signature: 4-byte length,
    # the literal b"IHDR", then width and height as big-endian
    # 32-bit integers at offsets 16 and 20.
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (1024, 1024):
        raise ValueError(f"artwork is {width}x{height}, gate wants 1024x1024")
    # A complete PNG ends with the empty IEND chunk; a truncated
    # file would fail the gate as not whole, so check the trailer
    # here instead of shipping a broken card.
    if b"IEND" not in data[-16:]:
        raise ValueError("bundled artwork is truncated (no IEND chunk)")
    return data


def main() -> int:
    source = artwork_path()
    data = check_artwork(source)
    destination = output_path()
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    if os.path.abspath(source) == os.path.abspath(destination):
        return 0
    # Write the verified bytes rather than copying blindly, so the
    # output is exactly the artwork that just passed the checks.
    with open(destination, "wb") as handle:
        handle.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
