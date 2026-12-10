
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse, parse_qs


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "vedios"

CLEANED_FILE = DATA_DIR / "cleaned_videos.json"
ORIGINAL_FILE = DATA_DIR / "videos.json"
OUTPUT_FILE = DATA_DIR / "cleaned_videos_metadata.json"


# ============================================================
# 2. SPEAKER ALIASES
# ============================================================

SPEAKER_ALIASES = {

    # BJP
    "Narendra Modi": [
        "narendra modi", "pm modi", "modi", "नरेंद्र मोदी"
    ],
    "Amit Shah": [
        "amit shah", "अमित शाह"
    ],
    "JP Nadda": [
        "jp nadda", "j p nadda", "jagat prakash nadda",
        "जेपी नड्डा"
    ],
    "Devendra Fadnavis": [
        "devendra fadnavis", "fadnavis", "देवेंद्र फडणवीस"
    ],
    "Nitin Gadkari": [
        "nitin gadkari", "गडकरी", "नितीन गडकरी"
    ],
    "Rajnath Singh": [
        "rajnath singh", "राजनाथ सिंह"
    ],
    "Yogi Adityanath": [
        "yogi adityanath", "योगी आदित्यनाथ"
    ],
    "Smriti Irani": [
        "smriti irani", "स्मृति ईरानी"
    ],
    "Shivraj Singh Chouhan": [
        "shivraj singh chouhan", "शिवराज सिंह चौहान"
    ],

    # Shiv Sena - Eknath Shinde
    "Eknath Shinde": [
        "eknath shinde", "एकनाथ शिंदे"
    ],
    "Shrikant Shinde": [
        "shrikant shinde", "श्रीकांत शिंदे"
    ],
    "Deepak Kesarkar": [
        "deepak kesarkar", "दीपक केसरकर"
    ],
    "Uday Samant": [
        "uday samant", "उदय सामंत"
    ],
    "Sanjay Shirsat": [
        "sanjay shirsat", "संजय शिरसाट"
    ],
    "Gulabrao Patil": [
        "gulabrao patil", "गुलाबराव पाटील"
    ],

    # NCP - Ajit Pawar
    "Ajit Pawar": [
        "ajit pawar", "अजित पवार"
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
    "Dhananjay Munde": [
        "dhananjay munde", "धनंजय मुंडे"
    ],

    # Congress
    "Rahul Gandhi": [
        "rahul gandhi", "राहुल गांधी"
    ],
    "Mallikarjun Kharge": [
        "mallikarjun kharge", "खर्गे", "मल्लिकार्जुन खर्गे"
    ],
    "Priyanka Gandhi": [
        "priyanka gandhi", "प्रियंका गांधी"
    ],
    "Nana Patole": [
        "nana patole", "नाना पटोले"
    ],
    "Balasaheb Thorat": [
        "balasaheb thorat", "बाळासाहेब थोरात"
    ],
    "Prithviraj Chavan": [
        "prithviraj chavan", "पृथ्वीराज चव्हाण"
    ],
    "Vijay Wadettiwar": [
        "vijay wadettiwar", "विजय वडेट्टीवार"
    ],
    "Satej Patil": [
        "satej patil", "सतेज पाटील"
    ],
    "Sachin Pilot": [
        "sachin pilot", "सचिन पायलट"
    ],

    # Shiv Sena - Uddhav Thackeray
    "Uddhav Thackeray": [
        "uddhav thackeray", "उद्धव ठाकरे"
    ],
    "Aaditya Thackeray": [
        "aaditya thackeray", "aditya thackeray",
        "आदित्य ठाकरे"
    ],
    "Sanjay Raut": [
        "sanjay raut", "संजय राऊत"
    ],
    "Anil Parab": [
        "anil parab", "अनिल परब"
    ],
    "Vinayak Raut": [
        "vinayak raut", "विनायक राऊत"
    ],

    # NCP - Sharad Pawar
    "Sharad Pawar": [
        "sharad pawar", "शरद पवार"
    ],
    "Supriya Sule": [
        "supriya sule", "सुप्रिया सुळे"
    ],
    "Jayant Patil": [
        "jayant patil", "जयंत पाटील"
    ],
    "Jitendra Awhad": [
        "jitendra awhad", "जितेंद्र आव्हाड"
    ],

    # MNS
    "Raj Thackeray": [
        "raj thackeray", "राज ठाकरे"
    ],
    "Amit Thackeray": [
        "amit thackeray", "अमित ठाकरे"
    ],

    # Other parties
    "Asaduddin Owaisi": [
        "asaduddin owaisi", "असदुद्दीन ओवैसी"
    ],
    "Prakash Ambedkar": [
        "prakash ambedkar", "प्रकाश आंबेडकर"
    ],
    "Chandrashekhar Azad": [
        "chandrashekhar azad", "चंद्रशेखर आजाद"
    ],
}


# ============================================================
# 3. SPEAKER TO POLITICAL PARTY MAPPING
# ============================================================

SPEAKER_PARTY = {

    # BJP
    "Narendra Modi": "BJP",
    "Amit Shah": "BJP",
    "JP Nadda": "BJP",
    "Devendra Fadnavis": "BJP",
    "Nitin Gadkari": "BJP",
    "Rajnath Singh": "BJP",
    "Yogi Adityanath": "BJP",
    "Smriti Irani": "BJP",
    "Shivraj Singh Chouhan": "BJP",

    # Shiv Sena - Shinde
    "Eknath Shinde": "Shiv Sena (Shinde)",
    "Shrikant Shinde": "Shiv Sena (Shinde)",
    "Deepak Kesarkar": "Shiv Sena (Shinde)",
    "Uday Samant": "Shiv Sena (Shinde)",
    "Sanjay Shirsat": "Shiv Sena (Shinde)",
    "Gulabrao Patil": "Shiv Sena (Shinde)",

    # NCP - Ajit Pawar
    "Ajit Pawar": "NCP (Ajit Pawar)",
    "Praful Patel": "NCP (Ajit Pawar)",
    "Sunil Tatkare": "NCP (Ajit Pawar)",
    "Chhagan Bhujbal": "NCP (Ajit Pawar)",
    "Dhananjay Munde": "NCP (Ajit Pawar)",

    # Congress
    "Rahul Gandhi": "INC",
    "Mallikarjun Kharge": "INC",
    "Priyanka Gandhi": "INC",
    "Nana Patole": "INC",
    "Balasaheb Thorat": "INC",
    "Prithviraj Chavan": "INC",
    "Vijay Wadettiwar": "INC",
    "Satej Patil": "INC",
    "Sachin Pilot": "INC",

    # Shiv Sena - Uddhav Thackeray
    "Uddhav Thackeray": "Shiv Sena (UBT)",
    "Aaditya Thackeray": "Shiv Sena (UBT)",
    "Sanjay Raut": "Shiv Sena (UBT)",
    "Anil Parab": "Shiv Sena (UBT)",
    "Vinayak Raut": "Shiv Sena (UBT)",

    # NCP - Sharad Pawar
    "Sharad Pawar": "NCP (Sharad Pawar)",
    "Supriya Sule": "NCP (Sharad Pawar)",
    "Jayant Patil": "NCP (Sharad Pawar)",
    "Jitendra Awhad": "NCP (Sharad Pawar)",

    # MNS
    "Raj Thackeray": "MNS",
    "Amit Thackeray": "MNS",

    # Other parties
    "Asaduddin Owaisi": "AIMIM",
    "Prakash Ambedkar": "VBA",
    "Chandrashekhar Azad": "Aazad Samaj Party",
}


# ============================================================
# 4. PLACE ALIASES
# ============================================================

PLACE_ALIASES = {

    "Mumbai": [
        "mumbai", "bombay", "मुंबई"
    ],
    "Thane": [
        "thane", "ठाणे"
    ],
    "Pune": [
        "pune", "पुणे"
    ],
    "Nashik": [
        "nashik", "nasik", "नाशिक"
    ],
    "Nagpur": [
        "nagpur", "नागपूर"
    ],
    "Chhatrapati Sambhajinagar": [
        "chhatrapati sambhajinagar", "sambhajinagar",
        "aurangabad", "छत्रपती संभाजीनगर", "औरंगाबाद"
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
    "Ahilyanagar": [
        "ahilyanagar", "ahmednagar", "अहिल्यानगर", "अहमदनगर"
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
    "Dharashiv": [
        "dharashiv", "osmanabad", "धाराशिव", "उस्मानाबाद"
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
# 5. TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    if not text:
        return ""

    text = unicodedata.normalize("NFC", str(text))
    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\u0900-\u097f\s]",
        " ",
        text
    )

    return re.sub(r"\s+", " ", text).strip()


# ============================================================
# 6. ALIAS MATCHING
# ============================================================

def lookup_canonical(text, alias_dictionary):

    normalized_text = normalize_text(text)

    # Check longer aliases first to reduce partial-name matches
    aliases_to_check = []

    for canonical, aliases in alias_dictionary.items():
        for alias in aliases:
            aliases_to_check.append(
                (canonical, normalize_text(alias))
            )

    aliases_to_check.sort(
        key=lambda item: len(item[1]),
        reverse=True
    )

    for canonical, alias in aliases_to_check:

        if not alias:
            continue

        pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"

        if re.search(pattern, normalized_text):
            return canonical

    return None


# ============================================================
# 7. SPEAKER AND PLACE EXTRACTION
# ============================================================

def extract_speaker_place(title, description):

    combined_text = f"{title or ''} {description or ''}"

    speaker = lookup_canonical(
        combined_text,
        SPEAKER_ALIASES
    )

    place = lookup_canonical(
        title,
        PLACE_ALIASES
    )

    if place is None:
        place = lookup_canonical(
            description,
            PLACE_ALIASES
        )

    return speaker, place


# ============================================================
# 8. YOUTUBE VIDEO ID EXTRACTION
# ============================================================

def get_video_id(url):

    if not url:
        return None

    try:

        parsed = urlparse(url)
        query = parse_qs(parsed.query)

        if "v" in query:
            return query["v"][0]

        if parsed.hostname in ("youtu.be", "www.youtu.be"):
            return parsed.path.strip("/").split("/")[0]

        if parsed.path.startswith("/shorts/"):
            return parsed.path.split("/")[2]

        if parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]

    except Exception:
        pass

    return None


# ============================================================
# 9. METADATA EXTRACTION
# ============================================================

def extract_metadata():

    # Read cleaned videos
    with open(CLEANED_FILE, "r", encoding="utf-8") as f:
        cleaned_videos = json.load(f)

    # Read original videos
    with open(ORIGINAL_FILE, "r", encoding="utf-8") as f:
        original_videos = json.load(f)

    print(f"Loaded cleaned videos: {len(cleaned_videos)}")
    print(f"Loaded original videos: {len(original_videos)}")

    # Create lookup using video ID
    original_by_id = {}

    for video in original_videos:

        video_id = (
            video.get("video_id")
            or video.get("id")
        )

        if not video_id:
            video_id = get_video_id(video.get("url"))

        if video_id:
            original_by_id[video_id] = video

    metadata = []

    matched_count = 0
    unmatched_count = 0

    for item in cleaned_videos:

        # Our Maharashtra code stores dictionaries
        if not isinstance(item, dict):
            print("Skipping unexpected entry:", item)
            continue

        url = item.get("url")

        video_id = (
            item.get("video_id")
            or item.get("id")
            or get_video_id(url)
        )

        if not video_id or not url:
            unmatched_count += 1
            continue

        original_video = original_by_id.get(video_id)

        # Use original record when available
        if original_video is not None:
            matched_count += 1
        else:
            unmatched_count += 1
            original_video = item

        title = (
            original_video.get("title")
            or item.get("title")
            or ""
        )

        description = (
            original_video.get("description")
            or item.get("description")
            or ""
        )

        # Extract speaker and place
        speaker, place = extract_speaker_place(
            title,
            description
        )

        # Use already extracted values as fallback
        if speaker is None:
            speaker = (
                original_video.get("speaker")
                or item.get("speaker")
            )

        if place is None:
            place = (
                original_video.get("place")
                or item.get("place")
            )

        # Identify actual political party
        party = SPEAKER_PARTY.get(speaker) if speaker else None

        # Save ONLY the five requested fields
        metadata.append({
            "id": video_id,
            "url": url,
            "speaker": speaker,
            "party": party,
            "place": place
        })

    # Save metadata JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            metadata,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("\n====================================")
    print("METADATA EXTRACTION COMPLETED")
    print("====================================")

    print(f"Cleaned videos       : {len(cleaned_videos)}")
    print(f"Matched with original: {matched_count}")
    print(f"Unmatched            : {unmatched_count}")
    print(f"Metadata records     : {len(metadata)}")

    print(f"\nSaved to: {OUTPUT_FILE}")


# ============================================================
# 10. RUN
# ============================================================

if __name__ == "__main__":
    extract_metadata()
