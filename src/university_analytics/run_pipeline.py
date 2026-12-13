"""One command: IPEDS pull -> bronze -> silver -> gold.

Usage: python -m university_analytics.run_pipeline [--year 2023] [--skip-pull]
"""

from __future__ import annotations

import argparse

from university_analytics import build_gold, build_silver, pull_ipeds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2023)
    parser.add_argument("--skip-pull", action="store_true",
                        help="reuse existing bronze downloads")
    args = parser.parse_args()
    if not args.skip_pull:
        for entry in pull_ipeds.pull_all(args.year):
            print(f"bronze {entry['component']}: {entry['rows']} rows")
    for table, rows in build_silver.build(args.year).items():
        print(f"silver {table}: {rows} rows")
    for table, rows in build_gold.build().items():
        print(f"gold {table}: {rows} rows")
    print("pipeline complete: data tests passed at silver and gold")


if __name__ == "__main__":
    main()
