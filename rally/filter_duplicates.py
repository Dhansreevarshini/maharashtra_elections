
import json
import re
import csv
import os
from difflib import SequenceMatcher
from collections import Counter
from yt_dlp import YoutubeDL

# =====================================================
# CONFIGURATION
# =====================================================

INPUT_FILE = "vedios/cleaned_videos_metadata.json"

OUTPUT_FILE = "vedios/cleaned_videos_metadata_filtered.json"
REMOVED_FILE = "vedios/removed_videos_report.csv"
REVIEW_FILE = "vedios/manual_review_videos.csv"

# Similarity threshold for duplicate titles
DUPLICATE_THRESHOLD = 0.96

# Duration difference allowed for duplicate detection
DURATION_TOLERANCE = 90

# Explicit non-speech content indicators
NON_SPEECH_KEYWORDS = [
    "roadshow",
    "road show",
    "bike rally",
    "motorcycle rally",
    "vehicle rally",
    "car rally",
    "padyatra",
    "padayatra",
    "foot march",
    "march past",
    "procession",
    "campaign procession",
    "vehicle procession",
    "bike procession",
    "rally procession",
    "campaign march",
    "election march",
    "campaign song",
    "election song",
    "party song",
    "political song",
    "music video",
    "dance performance",
    "only songs",
    "song collection",
    "slogans only"
]

# Additional song indicators
SONG_KEYWORDS = [
    "campaign song",
    "election song",
    "party song",
    "political song",
    "music video",
    "song collection"
]


# =====================================================
# TEXT CLEANING
# =====================================================

def normalize_text(text):

    text = str(text or "").lower()

    text = re.sub(r"https?://\S+", "", text)

    text = re.sub(r"[^a-z0-9]+", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def contains_keyword(text, keywords):

    text = normalize_text(text)

    for keyword in keywords:

        keyword = normalize_text(keyword)

        if keyword and keyword in text:
            return keyword

    return None


# =====================================================
# FETCH YOUTUBE METADATA
# =====================================================

ydl_options = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "extract_flat": False,
    "ignoreerrors": False
}

ydl = YoutubeDL(ydl_options)


def get_video_metadata(record):

    video_id = record.get("id")

    url = record.get("url")

    if not url and video_id:
        url = f"https://www.youtube.com/watch?v={video_id}"

    if not url:
        raise ValueError("Missing video URL")

    info = ydl.extract_info(url, download=False)

    if not info:
        raise ValueError("Metadata unavailable")

    return {
        **record,
        "id": info.get("id") or video_id,
        "url": info.get("webpage_url") or url,
        "title": info.get("title") or "",
        "description": info.get("description") or "",
        "channel": info.get("channel") or "",
        "duration": info.get("duration"),
        "upload_date": info.get("upload_date"),
        "view_count": info.get("view_count")
    }


# =====================================================
# NON-SPEECH DETECTION
# =====================================================

def classify_video(record):

    title = normalize_text(record.get("title", ""))
    description = normalize_text(record.get("description", ""))

    combined_text = title + " " + description

    # Check title and description for explicit indicators
    keyword = contains_keyword(
        combined_text,
        NON_SPEECH_KEYWORDS
    )

    if keyword:

        return "NON_SPEECH", keyword

    return "KEEP", None


# =====================================================
# DUPLICATE DETECTION
# =====================================================

def is_duplicate(record, kept_records):

    current_id = record.get("id")

    current_title = normalize_text(record.get("title", ""))

    current_duration = record.get("duration")

    # Exact ID match
    for previous in kept_records:

        if current_id and current_id == previous.get("id"):
            return True, "Exact duplicate ID"

    # Similar title + similar duration
    # Conservative matching to avoid deleting different rallies.

    if len(current_title) < 20:
        return False, None

    for previous in kept_records:

        previous_title = normalize_text(
            previous.get("title", "")
        )

        previous_duration = previous.get("duration")

        if len(previous_title) < 20:
            continue

        similarity = SequenceMatcher(
            None,
            current_title,
            previous_title
        ).ratio()

        if current_duration is None or previous_duration is None:
            continue

        duration_difference = abs(
            current_duration - previous_duration
        )

        if (
            similarity >= DUPLICATE_THRESHOLD
            and duration_difference <= DURATION_TOLERANCE
        ):

            return True, (
                f"Similar title ({similarity:.2f}) "
                f"and duration"
            )

    return False, None


# =====================================================
# MAIN CLEANING PIPELINE
# =====================================================

os.makedirs("vedios", exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    videos = json.load(f)

print("=" * 65)
print("MAHARASHTRA ELECTIONS - VIDEO METADATA CLEANING")
print("=" * 65)

print(f"\nOriginal videos: {len(videos)}")

kept_videos = []
removed_videos = []
review_videos = []

removed_counts = Counter()

# Cache metadata for repeated IDs
metadata_cache = {}

for index, record in enumerate(videos, start=1):

    print(
        f"\nProcessing {index}/{len(videos)}: "
        f"{record.get('id', 'Unknown ID')}"
    )

    try:

        video_id = record.get("id")

        if video_id in metadata_cache:
            enriched = metadata_cache[video_id].copy()

        else:
            enriched = get_video_metadata(record)
            metadata_cache[video_id] = enriched.copy()

        # Check duplicate
        duplicate, reason = is_duplicate(
            enriched,
            kept_videos
        )

        if duplicate:

            enriched["removal_reason"] = reason

            removed_videos.append(enriched)

            removed_counts["Duplicate"] += 1

            print("REMOVED: Duplicate")

            continue

        # Check non-speech content
        category, keyword = classify_video(enriched)

        if category == "NON_SPEECH":

            enriched["removal_reason"] = (
                f"Non-speech content: {keyword}"
            )

            removed_videos.append(enriched)

            removed_counts["Non-speech"] += 1

            print(f"REMOVED: {keyword}")

            continue

        # Keep the video
        enriched["filter_status"] = "Retained"

        kept_videos.append(enriched)

        print("RETAINED")

    except Exception as e:

        print(f"MANUAL REVIEW: {e}")

        review_record = record.copy()

        review_record["review_reason"] = str(e)

        review_videos.append(review_record)


# =====================================================
# SAVE OUTPUT FILES
# =====================================================

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

    json.dump(
        kept_videos,
        f,
        indent=4,
        ensure_ascii=False
    )


def save_csv(filename, records):

    if not records:
        return

    fields = sorted({
        key
        for record in records
        for key in record.keys()
    })

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)


save_csv(REMOVED_FILE, removed_videos)
save_csv(REVIEW_FILE, review_videos)


# =====================================================
# FINAL SUMMARY
# =====================================================

total_removed = len(removed_videos)

print("\n" + "=" * 65)
print("FINAL CLEANING SUMMARY")
print("=" * 65)

print(f"Original videos          : {len(videos)}")

print(
    f"Duplicate videos removed : "
    f"{removed_counts['Duplicate']}"
)

print(
    f"Non-speech videos removed: "
    f"{removed_counts['Non-speech']}"
)

print(f"TOTAL VIDEOS REMOVED     : {total_removed}")

print(f"Videos retained          : {len(kept_videos)}")

print(f"Videos needing review    : {len(review_videos)}")

print("-" * 65)

print(f"Total accounted records  : "
      f"{len(kept_videos) + total_removed + len(review_videos)}")

print("-" * 65)

print("\nOUTPUT FILES:")
print(OUTPUT_FILE)
print(REMOVED_FILE)
print(REVIEW_FILE)

print("=" * 65)
