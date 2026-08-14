import json
import os
import re
import sys
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns

# ==============================================================================
# JSON file from:
# https://www.reddit.com/r/LawAndOrder/comments/1vnx8s1/vote_the_ultimate_law_order_lineup_vote_for_your.json
# ==============================================================================

JSON_FILE = "comments.json"

if not os.path.exists(JSON_FILE):
    print(f"❌ Error: '{JSON_FILE}' not found in the current folder.")
    print("Please save the page from your browser into this directory.")
    sys.exit(1)

# ==============================================================================
# 1. BALLOT CODE MAPPINGS
# ==============================================================================
BALLOT = {
    "A": {
        "A1": "Capt. Donald Cragen (S1–3)",
        "A2": "Lt. Anita Van Buren (S4–20)",
        "A3": "Lt. Kate Dixon (S21–23)",
        "A4": "Lt. Jessica Brady (S24+)",
    },
    "B": {
        "B1": "Greevey & Logan (S1)",
        "B2": "Cerreta & Logan (S2–3)",
        "B3": "Briscoe & Logan (S3–5)",
        "B4": "Briscoe & Curtis (S6–9)",
        "B5": "Briscoe & Green (S10–14)",
        "B6": "Fontana & Green (S15–16)",
        "B7": "Fontana & Falco (S15)",
        "B8": "Green & Cassady (S17)",
        "B9": "Green & Lupo (S18)",
        "B10": "Lupo & Bernard (S18–20)",
        "B11": "Bernard & Cosgrove (S21)",
        "B12": "Cosgrove & Shaw (S22)",
        "B13": "Shaw & Riley (S23+)",
    },
    "C": {
        "C1": "Stone & Robinette (S1–3)",
        "C2": "Stone & Kincaid (S4)",
        "C3": "McCoy & Kincaid (S5–6)",
        "C4": "McCoy & Ross (S7–8)",
        "C5": "McCoy & Carmichael (S9–11)",
        "C6": "McCoy & Serena (S12–15)",
        "C7": "McCoy & Borgia (S15–16)",
        "C8": "McCoy & Rubirosa (S17)",
        "C9": "Cutter & Rubirosa (S18–20)",
        "C10": "Price & Maroun (S21+)",
    },
    "D": {
        "D1": "Alfred Wentworth (Pilot)",
        "D2": "Adam Schiff (S1–10)",
        "D3": "Nora Lewin (S11–12)",
        "D4": "Arthur Branch (S13–17)",
        "D5": "Jack McCoy (S18–23)",
        "D6": "Nicholas Baxter (S23+)",
    },
}

PATTERN = re.compile(r"\b([A-D])[\s\-_:]*?(\d{1,2})\b", re.IGNORECASE)

# ==============================================================================
# 2. LOAD AND EXTRACT COMMENTS
# ==============================================================================
with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# Structure: data[0] is the post itself, data[1] is the comment listing
comments_tree = data[1]["data"]["children"]


def extract_comments(children):
    """Recursively pulls all comments and nested replies."""
    all_comments = []
    for item in children:
        if item.get("kind") == "t1":  # 't1' = comment
            body = item["data"].get("body", "")
            author = item["data"].get("author", "")
            all_comments.append({"author": author, "body": body})

            replies = item["data"].get("replies")
            if isinstance(replies, dict):
                all_comments.extend(
                    extract_comments(replies["data"]["children"])
                )
    return all_comments


comments = extract_comments(comments_tree)
print(f"Loaded {len(comments)} comment(s) from {JSON_FILE}.")

# ==============================================================================
# 3. TALLY VOTES
# ==============================================================================
votes = {"A": [], "B": [], "C": [], "D": []}

for c in comments:
    # Separate bonus discussion from the core ballot codes
    ballot_section = re.split(r"\bbonus\b", c["body"], flags=re.IGNORECASE)[0]

    user_votes = {"A": set(), "B": set(), "C": set(), "D": set()}
    matches = PATTERN.findall(ballot_section)

    for cat_raw, num_raw in matches:
        cat = cat_raw.upper()
        code = f"{cat}{num_raw}"
        if cat in BALLOT and code in BALLOT[cat]:
            user_votes[cat].add(code)

    for cat in ["A", "B", "C", "D"]:
        for valid_code in user_votes[cat]:
            votes[cat].append(valid_code)

# ==============================================================================
# 5. GENERATE MODERN POLISHED RESULTS CHART
# ==============================================================================
# Set styling theme
sns.set_theme(style="white", font="sans-serif")
fig, axes = plt.subplots(2, 2, figsize=(18, 13), facecolor="#0f172a")

# Main Title Header & Subtitle (Removed letterspacing)
fig.suptitle(
    "THE ULTIMATE LAW & ORDER LINEUP",
    fontsize=24,
    fontweight="black",
    color="#f8fafc",
    y=0.97,
)
fig.text(
    0.5,
    0.935,
    "Community Voting Results Across 24+ Seasons | 27th Precinct & DA's Office",
    ha="center",
    fontsize=12,
    color="#94a3b8",
    style="italic",
)

panels = [
    ("POLICE CAPT/LT", "A", axes[0, 0]),
    ("LEAD DETECTIVE/PARTNER", "B", axes[0, 1]),
    ("PROSECUTION TEAMS", "C", axes[1, 0]),
    ("DISTRICT ATTORNEYS", "D", axes[1, 1]),
]

# Color palette: Slate blue base with a prominent Gold accent for the category winner
BASE_BAR_COLOR = "#38bdf8"
WINNER_BAR_COLOR = "#facc15"  # Gold / Amber

for title, cat, ax in panels:
    ax.set_facecolor("#1e293b")  # Dark slate card background

    counts = Counter(votes[cat])
    labels = [BALLOT[cat][code] for code in BALLOT[cat].keys()]
    values = [counts.get(code, 0) for code in BALLOT[cat].keys()]
    max_val = max(values) if values and max(values) > 0 else 1

    # Dynamically highlight the highest voted item(s)
    bar_colors = [
        WINNER_BAR_COLOR if (v == max_val and v > 0) else BASE_BAR_COLOR
        for v in values
    ]

    bars = ax.barh(
        labels,
        values,
        color=bar_colors,
        edgecolor="#0f172a",
        linewidth=1,
        height=0.68,
    )

    # Title & Sub-header styling
    ax.set_title(
        title,
        fontsize=13,
        fontweight="bold",
        color="#f8fafc",
        pad=12,
        loc="left",
    )
    ax.invert_yaxis()  # Chronological order from top to bottom

    # Clean axes and borders
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#475569")
    ax.spines["bottom"].set_color("#475569")

    # Tick formatting
    ax.tick_params(axis="y", colors="#e2e8f0", labelsize=10, length=0)
    ax.tick_params(axis="x", colors="#94a3b8", labelsize=9)
    ax.set_xlim(0, max_val + max(2, int(max_val * 0.2)))

    # Soft vertical gridlines only
    ax.xaxis.grid(True, linestyle="--", alpha=0.15, color="#ffffff")
    ax.set_axisbelow(True)

    # Add numeric vote badges
    for bar in bars:
        width = bar.get_width()
        if width > 0:
            is_winner = width == max_val
            label_color = "#fef08a" if is_winner else "#f8fafc"
            weight = "black" if is_winner else "bold"
            star = " 👑" if is_winner else ""

            ax.text(
                width + (max_val * 0.02),
                bar.get_y() + bar.get_height() / 2,
                f"{int(width)}{star}",
                va="center",
                fontsize=9.5,
                fontweight=weight,
                color=label_color,
            )

# Subtle footnote / credit
fig.text(
    0.95,
    0.015,
    "r/LawAndOrder Community Survey",
    ha="right",
    fontsize=9,
    color="#64748b",
)

plt.subplots_adjust(
    left=0.18, right=0.96, top=0.89, bottom=0.06, wspace=0.35, hspace=0.28
)

output_filename = "lo_results_chart.png"
plt.savefig(output_filename, dpi=300, facecolor=fig.get_facecolor())
plt.close()

print(f"✅ Polished chart generated and saved as: {output_filename}")