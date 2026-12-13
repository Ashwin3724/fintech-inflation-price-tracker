#!/usr/bin/env python3
"""
Inflation & Price Tracker entry point
  python main.py            # generate DB if needed + Streamlit
  python main.py --generate # only run scraper simulation
  python main.py --test
"""

import argparse
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, "data", "prices.db")


def generate():
    from data.generate_prices import simulate_scraper_run
    simulate_scraper_run(DB)


def run_tests():
    result = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"], cwd=ROOT)
    sys.exit(result.returncode)


def run_app():
    if not os.path.exists(DB):
        print("No DB found. Running scraper simulation...")
        generate()
    print("Launching Streamlit...")
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py", "--server.headless", "true"],
        cwd=ROOT
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.generate:
        generate()
    elif args.test:
        run_tests()
    else:
        run_app()


if __name__ == "__main__":
    main()
