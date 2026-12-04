"""Find people in a saved RealSense color image."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

from decode_depth import decode_depth


def find_people(image, model, confidence=0.4):
    result = model.predict(image, classes=[0], conf=confidence, verbose=False)[0]
    height, width = image.shape[:2]
    people = []

    for box in result.boxes:
        left, top, right, bottom = map(round, box.xyxy[0].tolist())
        x = max(0, min(width - 1, round((left + right) / 2)))
        y = max(0, min(height - 1, round(top + 0.35 * (bottom - top))))
        people.append({
            "id": len(people) + 1,
            "confidence": float(box.conf.item()),
            "bbox_xyxy": [left, top, right, bottom],
            "sample_pixel_xy": [x, y],
        })
    return people


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Capture folder or RGB image")
    parser.add_argument("--confidence", type=float, default=0.4)
    args = parser.parse_args()
    if not 0 < args.confidence <= 1:
        parser.error("--confidence must be greater than 0 and at most 1")

    source = args.source / "rgb.jpg" if args.source.is_dir() else args.source
    image = cv2.imread(str(source))
    if image is None:
        parser.error(f"Could not read {source}")

    depth = decode_depth(source.parent)
    if depth.shape != image.shape[:2]:
        parser.error("RGB and depth dimensions differ. Use an aligned capture.")

    people = find_people(image, YOLO("yolo11n.pt"), args.confidence)
    for person in people:
        left, top, right, bottom = person["bbox_xyxy"]
        x, y = person["sample_pixel_xy"]
        # Sample an 11-by-11 patch, clipped to the image and person box.
        patch = depth[
            max(0, top, y - 5):min(depth.shape[0], bottom + 1, y + 6),
            max(0, left, x - 5):min(depth.shape[1], right + 1, x + 6),
        ]
        valid = patch[np.isfinite(patch) & (patch > 0)]
        depth_inches = float(np.median(valid)) if valid.size else None
        person["depth_inches"] = depth_inches
        depth_label = f"{depth_inches:.1f} in" if depth_inches is not None else "depth unavailable"
        label = f'Person {person["id"]} | {depth_label}' 
        cv2.rectangle(image, (left, top), (right, bottom), (0, 220, 0), 2)
        cv2.circle(image, (x, y), 5, (0, 220, 255), -1)
        cv2.putText(image, label, (max(0, left), max(20, top - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 220, 0), 2)

    preview = source.with_name("people.jpg")
    if preview.resolve() == source.resolve():
        parser.error("Use the original RGB image as input.")
    if not cv2.imwrite(str(preview), image):
        raise OSError(f"Could not save {preview}")
    output = source.with_name("people.json")
    output.write_text(json.dumps({"people": people}, indent=2) + "\n",
                      encoding="utf-8")
    print(f"Found {len(people)} people. Saved {preview} and {output}.")


if __name__ == "__main__":
    main()
