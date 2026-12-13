# Inflation & Price Tracker

**Track price changes across categories, build a CPI-style index, and raise anomaly alerts when a category spikes.**

Portfolio FinTech project: synthetic multi-year price series, SQLite persistence, weighted CPI, statistical anomaly detection, dark Streamlit dashboard.

## What It Does

- Maintains monthly price indices for 10 CPI-style categories (Food, Housing, Energy, Healthcare, etc.).
- Computes a weighted aggregate CPI with MoM and YoY changes.
- Detects category-level anomalies via z-score on month-over-month moves (planted spikes included for demo).
- Surfaces everything in a dark fintech dashboard with charts and alert list.

The scraper is a deterministic simulation that regenerates the series (easy to replace later with real scrapers or APIs).

## Architecture

```
[Scraper Simulation]  data/generate_prices.py
   10 categories x 36 months + planted spikes
           |
[SQLite]  prices | cpi | anomalies | meta
           |
[PriceTracker]  src/tracker.py
   queries, CPI, anomaly filter, category summary
           |
[Streamlit]  KPI cards, CPI chart, category lines, alerts, table
```

## Tech Stack

- Python 3.10+
- Pandas / NumPy
- SQLite
- Streamlit + Plotly
- Pytest

No external paid APIs.

## How to Run

```bash
cd fintech-inflation-price-tracker
pip install -r requirements.txt

python main.py                 # generate DB if needed + launch UI
python main.py --generate      # only rebuild SQLite
python main.py --test
streamlit run app/streamlit_app.py
```

## Project Structure

```
fintech-inflation-price-tracker/
├── app/
│   └── streamlit_app.py
├── src/
│   └── tracker.py
├── data/
│   ├── generate_prices.py
│   └── prices.db            # generated
├── tests/
│   └── test_tracker.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## License

MIT — portfolio / educational use. Synthetic data only.
