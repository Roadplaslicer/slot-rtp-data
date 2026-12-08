#!/usr/bin/env python3
"""Print the Gates of Olympus RTP sheet.

House edge is 100 minus a single printed RTP. It is not a studio figure.
Gates of Olympus 2500 has no single RTP: the game page and the campaign page
disagree, so that cell stays blank. The script does not fetch the pages.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "gates-of-olympus-rtp.csv"
PAIRS = (
    ("rtp_game_page", "rtp_source"),
    ("volatility", "volatility_source"),
    ("max_win", "max_win_source"),
)


def main() -> None:
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 4:
        sys.exit(f"expected 4 rows, got {len(rows)}")
    by_name = {}
    print("game\trtp\thouse_edge\tvolatility\tmax_win")
    for row in rows:
        game = row["game"]
        by_name[game] = row
        for value_key, source_key in PAIRS:
            value = row[value_key].strip()
            source = row[source_key].strip()
            if value and not source.startswith("https://"):
                sys.exit(f"{game}: {value_key} has no https source")
            if source and not source.startswith("https://"):
                sys.exit(f"{game}: bad source in {source_key}")
        rtp_text = row["rtp_game_page"].strip()
        edge = "—"
        if rtp_text:
            rtp = float(rtp_text)
            if not 90 <= rtp <= 100:
                sys.exit(f"{game}: rtp out of range {rtp}")
            edge = f"{100 - rtp:.2f}"
        print(
            f"{game}\t{rtp_text or '—'}\t{edge}\t"
            f"{row['volatility'].strip() or '—'}\t{row['max_win'].strip() or '—'}"
        )
    original = by_name["Gates of Olympus"]
    if original["max_win"].strip():
        sys.exit("original max win must stay blank; the studio pages do not print one")
    olympus_2500 = by_name["Gates of Olympus 2500"]
    if olympus_2500["rtp_game_page"].strip():
        sys.exit("2500 must not carry a single RTP while the studio pages disagree")
    notes = olympus_2500["notes"]
    if "96.51%" not in notes or "96.52%" not in notes:
        sys.exit("2500 notes must record both printed RTP strings")
    super_scatter = by_name["Gates of Olympus Super Scatter"]
    if super_scatter["rtp_game_page"].strip() or super_scatter["volatility"].strip():
        sys.exit("Super Scatter RTP and volatility were not on the game page")
    print("2500 rtp not reconciled: game page prints 96.51%; campaign page prints 96.52%")


if __name__ == "__main__":
    main()
