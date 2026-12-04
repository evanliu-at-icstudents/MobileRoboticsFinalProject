"""Estimate chair IDs from RealSense detections and a classroom map."""

import argparse
import json
import math
from pathlib import Path


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def match_people(people, room, intrinsics, yaw_deg, pitch_deg,
                 max_distance, min_gap):
    camera = room["camera"]["position"]
    yaw, pitch = map(math.radians, (yaw_deg, pitch_deg))
    forward = (math.cos(yaw), math.sin(yaw))
    right = (-math.sin(yaw), math.cos(yaw))

    matches = []
    for person in people:
        match = {"person_id": person["id"], "chair_id": None}
        matches.append(match)

        pixel = person.get("sample_pixel_xy")
        z = person.get("depth_inches")
        if pixel is None or z is None or not math.isfinite(z) or z <= 0:
            match["status"] = "depth_unavailable"
            continue

        u, v = pixel
        x = z * (u - intrinsics["ppx"]) / intrinsics["fx"]
        y = z * (v - intrinsics["ppy"]) / intrinsics["fy"]
        ground_forward = z * math.cos(pitch) - y * math.sin(pitch)

        offset_first = ground_forward * forward[0] + x * right[0]
        offset_second = ground_forward * forward[1] + x * right[1]
        width = camera["width"] + offset_second
        depth = camera["depth"] + offset_first

        match["estimated_position_inches"] = [round(width, 2), round(depth, 2)]
        match["horizontal_angle_deg"] = round(math.degrees(math.atan2(x, z)), 2)

        candidates = sorted(
            (math.hypot(width - chair_width, depth - chair_depth), chair_id)
            for chair_id, (chair_width, chair_depth) in (
                (chair["id"], chair["center"]) for chair in room["chairs"]
            )
        )
        match["nearest_chairs"] = [
            {"chair_id": chair_id, "offset_inches": round(offset, 2)}
            for offset, chair_id in candidates[:2]
        ]

        best_offset, best_id = candidates[0]
        if best_offset > max_distance:
            match["status"] = "too_far"
        elif len(candidates) > 1 and candidates[1][0] - best_offset <= min_gap:
            match["status"] = "ambiguous"
        else:
            match.update(status="estimated", chair_id=best_id)

    counts = {}
    for match in matches:
        chair_id = match["chair_id"]
        if chair_id is not None:
            counts[chair_id] = counts.get(chair_id, 0) + 1

    for match in matches:
        if counts.get(match["chair_id"], 0) > 1:
            match.update(status="duplicate_candidate", chair_id=None)

    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="Folder with people.json and metadata.json")
    parser.add_argument("classroom", type=Path, help="Path to classroom.json")
    parser.add_argument("--yaw", type=float, required=True,
                        help="Use the same yaw value as in the original run")
    parser.add_argument("--pitch", type=float, default=0,
                        help="Degrees down from level")
    parser.add_argument("--max-distance", type=float, default=18,
                        help="Maximum offset from a chair center in inches")
    parser.add_argument("--min-gap", type=float, default=4,
                        help="Minimum lead over the second closest chair in inches")
    args = parser.parse_args()

    try:
        room = load_json(args.classroom)["classroom"]
        if room["units"] != "inches" or not room["chairs"]:
            raise ValueError("The map must use inches and contain chairs.")

        intrinsics = load_json(args.capture / "metadata.json")["intrinsics"]
        people = load_json(args.capture / "people.json")["people"]
        matches = match_people(
            people, room, intrinsics, args.yaw, args.pitch,
            args.max_distance, args.min_gap,
        )

        output = args.capture / "seat_guesses.json"
        output.write_text(
            json.dumps({"matches": matches}, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as error:
        parser.error(str(error))

    for match in matches:
        result = match["chair_id"] or match["status"]
        print(f"Person {match['person_id']}: {result}")
    print(f"Saved {output}")

    assignments = load_json(args.classroom)["seat_assignments"]
    occupied_chairs = {
        match["chair_id"]
        for match in matches
        if match["chair_id"] is not None
    }
    assigned_chairs = {entry["chair_id"] for entry in assignments}

    present = [
        entry["student"]
        for entry in assignments
        if entry["chair_id"] in occupied_chairs
    ]
    absent = [
        entry["student"]
        for entry in assignments
        if entry["chair_id"] not in occupied_chairs
    ]
    extra = sum(match["chair_id"] not in assigned_chairs for match in matches)

    print("\nAttendance")
    print("Here:", ", ".join(sorted(present)) or "None")
    print("Not detected at assigned seat:", ", ".join(sorted(absent)) or "None")
    print(f"Extra people detected: {extra}")


if __name__ == "__main__":
    main()