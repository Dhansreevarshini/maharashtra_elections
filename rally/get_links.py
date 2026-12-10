
import re
import json
import unicodedata
import yt_dlp

from pathlib import Path
from difflib import SequenceMatcher
from datetime import datetime


# ============================================================
# 1. CONFIGURATION
# ============================================================

QUERIES = [
    # English
    "Maharashtra Assembly Election 2024 rally",
    "Maharashtra election 2024 political speech",
    "Maharashtra election campaign 2024 public meeting",
    "Maharashtra Vidhan Sabha election rally 2024",
    "Maharashtra election 2024 jansabha",
    "Maharashtra election 2024 BJP rally",
    "Maharashtra election 2024 Congress rally",
    "Maharashtra election 2024 Shiv Sena rally",
    "Maharashtra election 2024 NCP rally",
    "Maharashtra election 2024 Uddhav Thackeray speech",
    "Maharashtra election 2024 Devendra Fadnavis speech",
    "Maharashtra election 2024 Sharad Pawar rally",
    "Maharashtra election 2024 Ajit Pawar rally",
    "Maharashtra election 2024 Rahul Gandhi rally",

    # Hindi
    "महाराष्ट्र विधानसभा चुनाव 2024 रैली",
    "महाराष्ट्र चुनाव 2024 भाषण",
    "महाराष्ट्र चुनाव 2024 जनसभा",
    "महाराष्ट्र चुनाव प्रचार 2024",
    "महाराष्ट्र विधानसभा चुनाव भाजपा रैली",
    "महाराष्ट्र विधानसभा चुनाव कांग्रेस रैली",
    "महाराष्ट्र चुनाव उद्धव ठाकरे भाषण",
    "महाराष्ट्र चुनाव देवेंद्र फडणवीस भाषण",
    "महाराष्ट्र चुनाव शरद पवार रैली",

    # Marathi
    "महाराष्ट्र विधानसभा निवडणूक 2024",
    "महाराष्ट्र निवडणूक 2024 जाहीर सभा",
    "महाराष्ट्र निवडणूक प्रचार सभा 2024",
    "महाराष्ट्र विधानसभा निवडणूक भाषण",
    "महाराष्ट्र निवडणूक 2024 राजकीय सभा",
    "महाराष्ट्र निवडणूक 2024 भाजपा सभा",
    "महाराष्ट्र निवडणूक 2024 काँग्रेस सभा",
    "महाराष्ट्र निवडणूक 2024 शिवसेना सभा",
    "महाराष्ट्र निवडणूक 2024 राष्ट्रवादी काँग्रेस सभा",
]

DATE_DMY = "18/11/2024"
DATE = datetime.strptime(DATE_DMY, "%d/%m/%Y")

STATE = "Maharashtra"

MIN_DURATION = 900
MAX_VIDEOS_PER_QUERY = 50

MIN_OVERLAP_FRACTION = 0.4

# Output folder: rally/vedios/
OUTPUT_DIR = Path(__file__).resolve().parent / "vedios"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. SPEAKER ALIASES
# ============================================================

SPEAKER_ALIASES = {

    "Narendra Modi": [
        "narendra modi", "pm modi", "modi",
        "नरेंद्र मोदी", "पंतप्रधान मोदी"
    ],

    "Amit Shah": [
        "amit shah", "अमित शाह"
    ],

    "JP Nadda": [
        "jp nadda", "j p nadda", "j.p. nadda",
        "जगन प्रकाश नड्डा", "जेपी नड्डा"
    ],

    "Devendra Fadnavis": [
        "devendra fadnavis", "fadnavis",
        "देवेंद्र फडणवीस", "देवेंद्र फडणवीस"
    ],

    "Eknath Shinde": [
        "eknath shinde", "एकनाथ शिंदे"
    ],

    "Uddhav Thackeray": [
        "uddhav thackeray", "उद्धव ठाकरे"
    ],

    "Aaditya Thackeray": [
        "aaditya thackeray", "aditya thackeray",
        "आदित्य ठाकरे"
    ],

    "Raj Thackeray": [
        "raj thackeray", "राज ठाकरे"
    ],

    "Sharad Pawar": [
        "sharad pawar", "शरद पवार"
    ],

    "Ajit Pawar": [
        "ajit pawar", "अजित पवार"
    ],

    "Supriya Sule": [
        "supriya sule", "सुप्रिया सुळे"
    ],

    "Rahul Gandhi": [
        "rahul gandhi", "राहुल गांधी"
    ],

    "Mallikarjun Kharge": [
        "mallikarjun kharge", "मल्लिकार्जुन खर्गे"
    ],

    "Priyanka Gandhi": [
        "priyanka gandhi", "प्रियंका गांधी"
    ],

    "Nana Patole": [
        "nana patole", "नाना पटोले"
    ],

    "Prithviraj Chavan": [
        "prithviraj chavan", "पृथ्वीराज चव्हाण"
    ],

    "Nitin Gadkari": [
        "nitin gadkari", "नितीन गडकरी"
    ],

    "Asaduddin Owaisi": [
        "asaduddin owaisi", "असदुद्दीन ओवैसी"
    ],

    "Prakash Ambedkar": [
        "prakash ambedkar", "प्रकाश आंबेडकर"
    ],

    "Yogi Adityanath": [
        "yogi adityanath", "योगी आदित्यनाथ"
    ],

    "Rajnath Singh": [
        "rajnath singh", "राजनाथ सिंह"
    ],

    "Smriti Irani": [
        "smriti irani", "स्मृति ईरानी"
    ],

    "Praful Patel": [
        "praful patel", "प्रफुल्ल पटेल"
    ],

    "Sunil Tatkare": [
        "sunil tatkare", "सुनील तटकरे"
    ],

    "Chhagan Bhujbal": [
        "chhagan bhujbal", "छगन भुजबळ"
    ],

    "Jayant Patil": [
        "jayant patil", "जयंत पाटील"
    ],

    "Sanjay Raut": [
        "sanjay raut", "संजय राऊत"
    ],

    "Deepak Kesarkar": [
        "deepak kesarkar", "दीपक केसरकर"
    ],

    "Gulabrao Patil": [
        "gulabrao patil", "गुलाबराव पाटील"
    ],

    "Vijay Wadettiwar": [
        "vijay wadettiwar", "विजय वडेट्टीवार"
    ],

    "Satej Patil": [
        "satej patil", "सतेज पाटील"
    ],

    "Dhananjay Munde": [
        "dhananjay munde", "धनंजय मुंडे"
    ],
}


# ============================================================
# 3. PLACE ALIASES
# ============================================================

PLACE_ALIASES = {

    "Mumbai": [
        "mumbai", "मुंबई", "bombay"
    ],

    "Thane": [
        "thane", "ठाणे"
    ],

    "Pune": [
        "pune", "पुणे"
    ],

    "Nashik": [
        "nashik", "नाशिक"
    ],

    "Nagpur": [
        "nagpur", "नागपूर"
    ],

    "Aurangabad": [
        "aurangabad", "छत्रपती संभाजीनगर",
        "sambhajinagar", "औरंगाबाद"
    ],

    "Kolhapur": [
        "kolhapur", "कोल्हापूर"
    ],

    "Solapur": [
        "solapur", "सोलापूर"
    ],

    "Satara": [
        "satara", "सातारा"
    ],

    "Sangli": [
        "sangli", "सांगली"
    ],

    "Ahmednagar": [
        "ahmednagar", "अहमदनगर", "ahilyanagar"
    ],

    "Jalgaon": [
        "jalgaon", "जळगाव"
    ],

    "Dhule": [
        "dhule", "धुळे"
    ],

    "Nanded": [
        "nanded", "नांदेड"
    ],

    "Latur": [
        "latur", "लातूर"
    ],

    "Beed": [
        "beed", "बीड"
    ],

    "Parbhani": [
        "parbhani", "परभणी"
    ],

    "Jalna": [
        "jalna", "जालना"
    ],

    "Osmanabad": [
        "osmanabad", "धाराशिव", "dharashiv"
    ],

    "Amravati": [
        "amravati", "अमरावती"
    ],

    "Akola": [
        "akola", "अकोला"
    ],

    "Yavatmal": [
        "yavatmal", "यवतमाळ"
    ],

    "Wardha": [
        "wardha", "वर्धा"
    ],

    "Chandrapur": [
        "chandrapur", "चंद्रपूर"
    ],

    "Gadchiroli": [
        "gadchiroli", "गडचिरोली"
    ],

    "Bhandara": [
        "bhandara", "भंडारा"
    ],

    "Gondia": [
        "gondia", "गोंदिया"
    ],

    "Ratnagiri": [
        "ratnagiri", "रत्नागिरी"
    ],

    "Sindhudurg": [
        "sindhudurg", "सिंधुदुर्ग"
    ],

    "Raigad": [
        "raigad", "रायगड"
    ],

    "Palghar": [
        "palghar", "पालघर"
    ],

    "Vasai": [
        "vasai", "वसई"
    ],

    "Virar": [
        "virar", "विरार"
    ],

    "Chiplun": [
        "chiplun", "चिपळूण"
    ],

    "Washim": [
        "washim", "वाशिम"
    ],

    "Buldhana": [
        "buldhana", "बुलढाणा"
    ],
}


# ============================================================
# 4. RELEVANT KEYWORDS
# ============================================================

RELEVANT_KEYWORDS = [
    "election",
    "elections",
    "rally",
    "speech",
    "campaign",
    "public meeting",
    "jansabha",
    "vidhan sabha",
    "assembly",
    "chunav",
    "bhashan",
    "sabha",
    "निवडणूक",
    "निवडणुका",
    "सभा",
    "जाहीर सभा",
    "भाषण",
    "प्रचार",
    "विधानसभा",
    "चुनाव",
    "रैली",
    "जनसभा",
]


# ============================================================
# 5. TEXT NORMALIZATION
# ============================================================

def _norm(text):

    if not text:
        return ""

    text = unicodedata.normalize("NFC", str(text))
    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\u0900-\u097f\u0d00-\u0d7f\s]",
        " ",
        text
    )

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 6. CANONICAL SPEAKER / PLACE LOOKUP
# ============================================================

def _lookup_canonical(text, aliases):

    normalized_text = _norm(text)

    sorted_aliases = sorted(
        aliases.items(),
        key=lambda item: max(
            len(_norm(alias)) for alias in item[1]
        ),
        reverse=True
    )

    for canonical_name, alias_list in sorted_aliases:

        for alias in alias_list:

            normalized_alias = _norm(alias)

            if normalized_alias and normalized_alias in normalized_text:
                return canonical_name

    return None


def extract_speaker_place(title, description=""):

    combined_text = f"{title} {description}"

    speaker = _lookup_canonical(
        combined_text,
        SPEAKER_ALIASES
    )

    place = _lookup_canonical(
        title,
        PLACE_ALIASES
    )

    if not place:
        place = _lookup_canonical(
            description,
            PLACE_ALIASES
        )

    return speaker, place


# ============================================================
# 7. YOUTUBE SEARCH
# ============================================================

def search_youtube(query, max_videos=MAX_VIDEOS_PER_QUERY):

    videos = []

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
        "ignoreerrors": True,
    }

    search_query = f"ytsearch{max_videos}:{query}"

    print(f"\nSearching: {query}")

    try:

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            search_results = ydl.extract_info(
                search_query,
                download=False
            )

            if not search_results:
                return videos

            entries = search_results.get("entries", [])

            for entry in entries:

                if not entry:
                    continue

                video_id = entry.get("id")

                if not video_id:
                    continue

                title = entry.get("title", "")
                description = entry.get("description", "")

                duration = entry.get("duration")

                if not duration or duration < MIN_DURATION:
                    continue

                upload_date = entry.get("upload_date")

                if not upload_date:
                    continue

                try:
                    upload_datetime = datetime.strptime(
                        upload_date,
                        "%Y%m%d"
                    )
                except ValueError:
                    continue

                if upload_datetime.date() > DATE.date():
                    continue

                # Keep videos identified as live streams
                was_live = entry.get("was_live")

                if not was_live:
                    continue

                # Remove result-related videos
                unwanted_keywords = [
                    "exit poll",
                    "election result",
                    "election results",
                    "vote counting",
                    "seat sharing",
                    "opinion poll",
                    "result analysis",
                    "निकाल",
                    "मतमोजणी",
                    "एक्झिट पोल",
                ]

                normalized_title = _norm(title)

                if any(
                    _norm(keyword) in normalized_title
                    for keyword in unwanted_keywords
                ):
                    continue

                # Check election-related keywords
                if not any(
                    _norm(keyword) in normalized_title
                    for keyword in RELEVANT_KEYWORDS
                ):
                    continue

                speaker, place = extract_speaker_place(
                    title,
                    description
                )

                video = {
                    "video_id": video_id,
                    "title": title,
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "duration": duration,
                    "channel": entry.get("channel"),
                    "channel_id": entry.get("channel_id"),
                    "upload_date": upload_date,
                    "release_timestamp": entry.get("release_timestamp"),
                    "description": description,
                    "view_count": entry.get("view_count"),
                    "thumbnail": entry.get("thumbnail"),
                    "tags": entry.get("tags"),
                    "categories": entry.get("categories"),
                    "search_query": query,
                    "speaker": speaker,
                    "place": place,
                    "live_status": entry.get("live_status"),
                    "was_live": was_live,
                }

                videos.append(video)

    except Exception as e:

        print(f"Error while searching '{query}': {e}")

    print(f"Videos found: {len(videos)}")

    return videos


# ============================================================
# 8. TITLE NORMALIZATION
# ============================================================

def normalize_title(title):

    title = _norm(title)

    noise_words = [
        "maharashtra",
        "election",
        "elections",
        "2024",
        "assembly",
        "vidhan sabha",
        "campaign",
        "speech",
        "rally",
        "live",
        "official",
        "full video",
        "full speech",
        "chunav",
        "bhashan",
        "jansabha",
        "निवडणूक",
        "निवडणुका",
        "विधानसभा",
        "भाषण",
        "सभा",
        "प्रचार",
        "चुनाव",
        "रैली",
    ]

    for word in noise_words:

        title = re.sub(
            r"\b" + re.escape(word) + r"\b",
            " ",
            title
        )

    title = re.sub(r"\s+", " ", title)

    return title.strip()


def title_similarity(title1, title2):

    title1 = normalize_title(title1)
    title2 = normalize_title(title2)

    if not title1 or not title2:
        return 0

    return SequenceMatcher(
        None,
        title1,
        title2
    ).ratio()


# ============================================================
# 9. DATE COMPARISON
# ============================================================

def same_date(video1, video2):

    date1 = video1.get("upload_date")
    date2 = video2.get("upload_date")

    if not date1 or not date2:
        return False

    try:

        d1 = datetime.strptime(date1, "%Y%m%d")
        d2 = datetime.strptime(date2, "%Y%m%d")

        return abs((d1 - d2).days) <= 2

    except ValueError:
        return False


# ============================================================
# 10. LIVE TIME WINDOW COMPARISON
# ============================================================

def live_window(video):

    timestamp = video.get("release_timestamp")
    duration = video.get("duration")

    if timestamp is None or duration is None:
        return None

    start = timestamp
    end = timestamp + duration

    return start, end


def time_windows_overlap(video1, video2):

    window1 = live_window(video1)
    window2 = live_window(video2)

    if not window1 or not window2:
        return False

    start1, end1 = window1
    start2, end2 = window2

    overlap = max(
        0,
        min(end1, end2) - max(start1, start2)
    )

    shorter_duration = min(
        video1["duration"],
        video2["duration"]
    )

    if shorter_duration <= 0:
        return False

    overlap_fraction = overlap / shorter_duration

    return overlap_fraction >= MIN_OVERLAP_FRACTION


# ============================================================
# 11. SAME EVENT DETECTION
# ============================================================

def same_event(video1, video2):

    speaker1 = video1.get("speaker")
    speaker2 = video2.get("speaker")

    place1 = video1.get("place")
    place2 = video2.get("place")

    # If both speakers are known but different,
    # consider them different events.
    if speaker1 and speaker2 and speaker1 != speaker2:
        return False

    # If both places are known but different,
    # consider them different events.
    if place1 and place2 and place1 != place2:
        return False

    window1 = live_window(video1)
    window2 = live_window(video2)

    # If both videos have the same known speaker and place
    if speaker1 and speaker2 and place1 and place2:

        if window1 and window2:
            return time_windows_overlap(video1, video2)

        return same_date(video1, video2)

    # If only one speaker is identified, avoid merging
    if bool(speaker1) != bool(speaker2):
        return False

    # Compare live windows if available
    if window1 and window2:

        if not time_windows_overlap(video1, video2):
            return False

        similarity = title_similarity(
            video1["title"],
            video2["title"]
        )

        # When the speaker is unknown, require title similarity
        if not speaker1 and similarity < 0.45:
            return False

        return True

    # Fallback: compare upload date and title
    if same_date(video1, video2):

        similarity = title_similarity(
            video1["title"],
            video2["title"]
        )

        return similarity >= 0.55

    return False


# ============================================================
# 12. GROUP SIMILAR VIDEOS USING UNION-FIND
# ============================================================

def group_similar_videos(videos):

    parent = list(range(len(videos)))

    def find(x):

        if parent[x] != x:
            parent[x] = find(parent[x])

        return parent[x]

    def union(x, y):

        root_x = find(x)
        root_y = find(y)

        if root_x != root_y:
            parent[root_y] = root_x

    for i in range(len(videos)):

        for j in range(i + 1, len(videos)):

            if same_event(videos[i], videos[j]):
                union(i, j)

    groups = {}

    for i, video in enumerate(videos):

        root = find(i)

        groups.setdefault(root, []).append(video)

    return list(groups.values())


# ============================================================
# 13. SELECT BEST VIDEO FROM EACH GROUP
# ============================================================

def select_best_from_groups(groups):

    cleaned_videos = []

    for group in groups:

        # Select the longest video
        best_video = max(
            group,
            key=lambda video: video.get("duration") or 0
        )

        best_video = best_video.copy()

        best_video["duplicate_count"] = len(group) - 1

        best_video["duplicate_sources"] = [
            {
                "title": video.get("title"),
                "url": video.get("url"),
                "channel": video.get("channel"),
            }
            for video in group
            if video.get("video_id") != best_video.get("video_id")
        ]

        cleaned_videos.append(best_video)

    return cleaned_videos


# ============================================================
# 14. SAVE JSON FILES
# ============================================================

def save_json(data, filename):

    output_path = OUTPUT_DIR / filename

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Saved: {output_path}")


# ============================================================
# 15. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 60)
    print("MAHARASHTRA ASSEMBLY ELECTION 2024")
    print("YOUTUBE RALLY VIDEO COLLECTION")
    print("=" * 60)

    all_videos = []

    # Search using all queries
    for query in QUERIES:

        results = search_youtube(query)

        all_videos.extend(results)

    print("\n" + "=" * 60)
    print("SEARCH COMPLETED")
    print("=" * 60)

    print(f"Total videos collected: {len(all_videos)}")

    # Remove exact duplicate video IDs
    unique_videos = {}

    for video in all_videos:

        video_id = video.get("video_id")

        if video_id:
            unique_videos[video_id] = video

    videos = list(unique_videos.values())

    print(f"Unique videos: {len(videos)}")

    # Save original search results
    save_json(
        videos,
        "videos.json"
    )

    # Group videos belonging to the same event
    print("\nGrouping similar videos...")

    groups = group_similar_videos(videos)

    print(f"Event groups identified: {len(groups)}")

    # Select the best video from each group
    cleaned_videos = select_best_from_groups(groups)

    print(f"Videos after deduplication: {len(cleaned_videos)}")

    # Save cleaned videos
    save_json(
        cleaned_videos,
        "cleaned_videos.json"
    )

    print("\n" + "=" * 60)
    print("PROCESS COMPLETED")
    print("=" * 60)

    print(f"Original videos: {len(videos)}")
    print(f"Cleaned videos: {len(cleaned_videos)}")
    print(f"Output folder: {OUTPUT_DIR}")


# ============================================================
# 16. RUN
# ============================================================

if __name__ == "__main__":
    main()
