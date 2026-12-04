import json
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pyrealsense2 as rs


OUTPUT_DIR = Path(__file__).resolve().parent / "captures"
WINDOW = "RealSense | S: save capture | Q: quit"


def write_image(path, image):
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Could not save {path}")


def save_capture(color, depth, intrinsics, depth_scale):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    folder = OUTPUT_DIR / timestamp
    folder.mkdir(parents=True)

    # OpenCV uses BGR channel order. Store the low byte in blue
    # and the high byte in green. Red stays zero.
    packed_depth = np.zeros((*depth.shape, 3), dtype=np.uint8)
    packed_depth[:, :, 0] = (depth & 0xFF).astype(np.uint8)
    packed_depth[:, :, 1] = (depth >> 8).astype(np.uint8)

    write_image(folder / "rgb.jpg", color)
    write_image(folder / "depth.bmp", packed_depth)

    metadata = {
        "depth_aligned_to": "color",
        "depth_scale_meters_per_unit": depth_scale,
        "invalid_depth_value": 0,
        "depth_bmp_encoding": "raw_depth = blue + 256 * green",
        "intrinsics": {
            "width": intrinsics.width,
            "height": intrinsics.height,
            "fx": intrinsics.fx,
            "fy": intrinsics.fy,
            "ppx": intrinsics.ppx,
            "ppy": intrinsics.ppy,
            "distortion_model": str(intrinsics.model),
            "distortion_coefficients": list(intrinsics.coeffs),
        },
    }
    (folder / "metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Saved capture to {folder}")


def main():
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)

    profile = pipeline.start(config)
    try:
        depth_scale = profile.get_device().first_depth_sensor().get_depth_scale()
        align = rs.align(rs.stream.color)
        print("Click the preview window, then press S to save or Q to quit.")

        while True:
            frames = align.process(pipeline.wait_for_frames())
            color_frame = frames.get_color_frame()
            depth_frame = frames.get_depth_frame()
            if not color_frame or not depth_frame:
                continue

            color = np.asanyarray(color_frame.get_data())
            depth = np.asanyarray(depth_frame.get_data())

            cv2.imshow(WINDOW, color)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break
            if key == ord("s"):
                intrinsics = depth_frame.profile.as_video_stream_profile().intrinsics
                save_capture(color, depth, intrinsics, depth_scale)
    finally:
        pipeline.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()