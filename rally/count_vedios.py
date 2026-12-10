
import json
from pathlib import Path
from collections import Counter


# ============================================================
# 1. FILE PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
METADATA_FILE = BASE_DIR / "vedios" / "final_videos_metadata_unique.json"


# ============================================================
# 2. ALLIANCE-PARTY MAPPING
# ============================================================

ALLIANCES = {

    "Mahayuti": [
        "BJP",
        "Shiv Sena (Shinde)",
        "NCP (Ajit Pawar)"
    ],

    "Maha Vikas Aghadi (MVA)": [
        "INC",
        "Shiv Sena (UBT)",
        "NCP (Sharad Pawar)"
    ]
}


# Parties outside the two major alliances will be
# grouped under Others.


# ============================================================
# 3. LOAD METADATA
# ============================================================

with open(METADATA_FILE, "r", encoding="utf-8") as f:
    videos = json.load(f)


print("=" * 60)
print("MAHARASHTRA ASSEMBLY ELECTIONS 2024")
print("VIDEO COUNT BY ALLIANCE AND PARTY")
print("=" * 60)

print(f"\nTotal metadata records: {len(videos)}")


# ============================================================
# 4. COUNT VIDEOS PER PARTY
# ============================================================

party_counts = Counter()

for video in videos:

    party = video.get("party")

    if party:
        party_counts[party] += 1


# ============================================================
# 5. COUNT VIDEOS PER ALLIANCE
# ============================================================

alliance_counts = {}

for alliance, parties in ALLIANCES.items():

    total = sum(
        party_counts[party]
        for party in parties
    )

    alliance_counts[alliance] = total


# ============================================================
# 6. PRINT ALLIANCE AND PARTY COUNTS
# ============================================================

print("\n" + "=" * 60)
print("ALLIANCE-WISE VIDEO COUNT")
print("=" * 60)

for alliance, total in alliance_counts.items():

    print(f"\n{alliance}: {total} videos")

    for party in ALLIANCES[alliance]:

        print(
            f"    {party}: {party_counts[party]} videos"
        )


# ============================================================
# 7. PARTIES OUTSIDE THE TWO ALLIANCES
# ============================================================

alliance_parties = set(
    party
    for parties in ALLIANCES.values()
    for party in parties
)

other_parties = {
    party: count
    for party, count in party_counts.items()
    if party not in alliance_parties
}

others_total = sum(other_parties.values())


print("\n" + "=" * 60)
print("OTHER PARTIES")
print("=" * 60)

for party, count in sorted(other_parties.items()):

    print(f"{party}: {count} videos")

print(f"\nTotal Others: {others_total} videos")


# ============================================================
# 8. FINAL SUMMARY
# ============================================================

classified_total = sum(alliance_counts.values()) + others_total

unknown_count = sum(
    1 for video in videos
    if not video.get("party")
)

print("\n" + "=" * 60)
print("FINAL SUMMARY")
print("=" * 60)

print(f"Mahayuti                 : {alliance_counts['Mahayuti']}")
print(
    f"Maha Vikas Aghadi (MVA) : "
    f"{alliance_counts['Maha Vikas Aghadi (MVA)']}"
)
print(f"Other parties            : {others_total}")
print(f"Unknown party            : {unknown_count}")
print("-" * 60)
print(f"Total classified         : {classified_total}")
print(f"Total metadata records   : {len(videos)}")

print("=" * 60)
