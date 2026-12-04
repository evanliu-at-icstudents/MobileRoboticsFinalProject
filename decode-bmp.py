import json
from pathlib import Path

import cv2
import numpy as np

folder = Path("captures/2026-12-04_10-13-09_811842")
packed = cv2.imread(str(folder / "depth.bmp"), cv2.IMREAD_COLOR)
if packed is None:
    raise FileNotFoundError(folder / "depth.bmp")

raw_depth = packed[:, :, 0].astype(np.uint16)
raw_depth |= packed[:, :, 1].astype(np.uint16) << 8

metadata = json.loads((folder / "metadata.json").read_text())
depth_inches = raw_depth * metadata["depth_scale_meters_per_unit"] / 0.0254
depth_inches[raw_depth == 0] = np.nan