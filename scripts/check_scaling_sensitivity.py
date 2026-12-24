"""Show how the fourth quadrant changes with the way axis scores are combined.

Prints aggregate counts and the three publicly named candidates only, never row-level data.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from build_portfolio_assets import AXIS_SCORES, CANDIDATES, FINAL_Y, load_final_results

from tei_pipeline.sensitivity import SCALINGS, sensitivity_table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final-results", required=True, type=Path)
    frame, _ = load_final_results(parser.parse_args().final_results)

    summary, members = sensitivity_table(frame, AXIS_SCORES, FINAL_Y)
    print(summary.round(3).to_string())
    variance = frame[AXIS_SCORES].var(ddof=0)
    print("\nShare of total axis variance:", (variance / variance.sum()).round(3).to_dict())
    print("In quadrant 4 under every scaling:", int(members[list(SCALINGS)].all(axis=1).sum()))
    print("In quadrant 4 under every variant:", int(members.all(axis=1).sum()))
    for district, dong in CANDIDATES:
        row = members[(frame["자치구"] == district) & (frame["행정동명"] == dong)].iloc[0]
        missing = ", ".join(row.index[~row]) or "-"
        print(f"{district} {dong}: {int(row.sum())}/{len(row)} (missing: {missing})")


if __name__ == "__main__":
    main()
