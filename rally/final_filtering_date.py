
import json

INPUT_FILE = "vedios/cleaned_videos_metadata_filtered.json"
OUTPUT_FILE = "vedios/final_videos_metadata.json"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    videos = json.load(f)

final_videos = []

for video in videos:

    final_record = {
        "id": video.get("id"),
        "url": video.get("url"),
        "speaker": video.get("speaker"),
        "party": video.get("party"),
        "duration": video.get("duration"),
        "date": None
    }

    # Convert YYYYMMDD to YYYY-MM-DD
    upload_date = video.get("upload_date")

    if upload_date and len(upload_date) == 8:
        final_record["date"] = (
            f"{upload_date[:4]}-"
            f"{upload_date[4:6]}-"
            f"{upload_date[6:]}"
        )

    final_videos.append(final_record)


with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(
        final_videos,
        f,
        indent=4,
        ensure_ascii=False
    )


print("=" * 50)
print("FINAL METADATA EXTRACTION")
print("=" * 50)

print(f"Total videos processed : {len(videos)}")
print(f"Total records created  : {len(final_videos)}")

print(f"\nOutput file: {OUTPUT_FILE}")

print("=" * 50)
