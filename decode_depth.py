import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def decode_depth(capture_folder):
    """Return depth[y, x] in inches. Missing readings are NaN."""
    folder = Path(capture_folder)
    bmp_path = folder / "depth.bmp"

    packed = cv2.imread(str(bmp_path), cv2.IMREAD_COLOR)
    if packed is None:
        raise OSError(f"Could not read {bmp_path}")

    # OpenCV reads channels as BGR. Blue holds the low byte,
    # and green holds the high byte.
    blue = packed[:, :, 0].astype(np.uint16)
    green = packed[:, :, 1].astype(np.uint16)
    raw_depth = blue | (green << 8)

    metadata = json.loads(
        (folder / "metadata.json").read_text(encoding="utf-8")
    )
    meters_per_unit = float(metadata["depth_scale_meters_per_unit"])
    depth_inches = raw_depth.astype(np.float64) * (meters_per_unit / 0.0254)
    depth_inches[raw_depth == metadata.get("invalid_depth_value", 0)] = np.nan

    return depth_inches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Decode a RealSense depth BMP.")
    parser.add_argument("capture_folder", type=Path)
    args = parser.parse_args()

    output = args.capture_folder / "depth_inches.npy"
    np.save(output, decode_depth(args.capture_folder))
    print(f"Saved {output}")