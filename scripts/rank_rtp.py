#!/usr/bin/env python3
"""Sort data/slots-rtp.csv by the studio RTP and print the house edge.

House edge is 100 minus the printed RTP. It is not a second figure from the studio.
The script does not fetch the source pages.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "slots-rtp.csv"


def main() -> None:
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        sys.exit("empty csv")
    for row in rows:
        try:
            rtp = float(row["rtp_percent"])
        except ValueError:
            sys.exit(f"rtp not a number: {row.get('game')}")
        if not 90 <= rtp <= 100:
            sys.exit(f"rtp out of range: {row['game']} {rtp}")
        source = row["source_url"]
        if not source.startswith("https://"):
            sys.exit(f"bad source: {row['game']}")
        row["_rtp"] = rtp
    rows.sort(key=lambda row: (-row["_rtp"], row["game"]))
    top = rows[0]
    print(f"rows {len(rows)}")
    print(
        f"highest {top['game']} {top['rtp_percent']}% "
        f"house_edge {100 - top['_rtp']:.2f}"
    )
    print("game\tprovider\trtp_percent\thouse_edge")
    for row in rows:
        print(
            f"{row['game']}\t{row['provider']}\t{row['rtp_percent']}\t"
            f"{100 - row['_rtp']:.2f}"
        )


if __name__ == "__main__":
    main()
