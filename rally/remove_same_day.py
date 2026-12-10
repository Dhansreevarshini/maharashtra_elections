
import json

INPUT_FILE = "vedios/final_videos_metadata.json"
OUTPUT_FILE = "vedios/final_videos_metadata_unique.json"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    videos = json.load(f)

unique_videos = {}
missing_fields_videos = []

removed_count = 0

for video in videos:

    party = video.get("party")
    speaker = video.get("speaker")
    date = video.get("date")

    # Retain records with missing grouping information
    if not party or not speaker or not date:

        missing_fields_videos.append(video)
        continue

    key = (
        party.strip().lower(),
        speaker.strip().lower(),
        date.strip()
    )

    if key not in unique_videos:

        unique_videos[key] = video

    else:

        existing_duration = unique_videos[key].get("duration") or 0
        current_duration = video.get("duration") or 0

        # Keep the video with higher duration
        if current_duration > existing_duration:

            unique_videos[key] = video

        removed_count += 1


# Combine unique videos and records with missing fields
final_videos = list(unique_videos.values()) + missing_fields_videos

# Save output
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

    json.dump(
        final_videos,
        f,
        indent=4,
        ensure_ascii=False
    )


# Final summary
print("=" * 60)
print("MAHARASHTRA ELECTIONS - DUPLICATE VIDEO CLEANING")
print("=" * 60)

print(f"Original videos              : {len(videos)}")
print(f"Duplicate videos removed     : {removed_count}")
print(f"Videos retained              : {len(final_videos)}")
print(f"Records with missing fields  : {len(missing_fields_videos)}")

print("-" * 60)

print(f"Output file: {OUTPUT_FILE}")

print("=" * 60)
