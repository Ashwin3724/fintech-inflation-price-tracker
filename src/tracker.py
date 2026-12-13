"""
Inflation & Price Tracker core: load from SQLite, CPI, anomalies, category stats.
"""

import sqlite3
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List
import os


class PriceTracker:
    def __init__(self, db_path: str):
        self.db_path = db_path
        if not os.path.exists(db_path):
            raise FileNotFoundError(f"Database not found: {db_path}. Run data generator first.")

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def get_prices(self, category: Optional[str] = None) -> pd.DataFrame:
        q = "SELECT * FROM prices"
        params = []
        if category:
            q += " WHERE category = ?"
            params.append(category)
        q += " ORDER BY date, category"
        with self._conn() as conn:
            df = pd.read_sql(q, conn, params=params)
        df["date"] = pd.to_datetime(df["date"])
        return df

    def get_cpi(self) -> pd.DataFrame:
        with self._conn() as conn:
            df = pd.read_sql("SELECT * FROM cpi ORDER BY date", conn)
        df["date"] = pd.to_datetime(df["date"])
        return df

    def get_anomalies(self, min_abs_z: float = 2.0) -> pd.DataFrame:
        with self._conn() as conn:
            df = pd.read_sql("SELECT * FROM anomalies ORDER BY date DESC", conn)
        if df.empty:
            return df
        df["date"] = pd.to_datetime(df["date"])
        return df[df["z_score"].abs() >= min_abs_z]

    def category_summary(self) -> pd.DataFrame:
        prices = self.get_prices()
        rows = []
        for cat, g in prices.groupby("category"):
            g = g.sort_values("date")
            first = g["price_index"].iloc[0]
            last = g["price_index"].iloc[-1]
            total_return = (last / first - 1) * 100
            mom = g["price_index"].pct_change().iloc[-1] * 100 if len(g) > 1 else 0
            yoy = (last / g["price_index"].iloc[-13] - 1) * 100 if len(g) >= 13 else None
            weight = g["weight"].iloc[0]
            rows.append({
                "category": cat,
                "weight": weight,
                "latest_index": round(last, 2),
                "total_change_pct": round(total_return, 2),
                "latest_mom_pct": round(mom, 3) if not pd.isna(mom) else None,
                "yoy_pct": round(yoy, 2) if yoy is not None else None,
            })
        return pd.DataFrame(rows).sort_values("total_change_pct", ascending=False)

    def latest_snapshot(self) -> Dict[str, Any]:
        cpi = self.get_cpi()
        anomalies = self.get_anomalies()
        summary = self.category_summary()
        latest_cpi = cpi.iloc[-1] if not cpi.empty else {}
        return {
            "latest_cpi": float(latest_cpi.get("cpi", 0)),
            "mom_pct": float(latest_cpi.get("mom_pct", 0)) if not pd.isna(latest_cpi.get("mom_pct")) else None,
            "yoy_pct": float(latest_cpi.get("yoy_pct", 0)) if not pd.isna(latest_cpi.get("yoy_pct")) else None,
            "n_categories": len(summary),
            "n_anomalies": len(anomalies),
            "top_rising": summary.head(3)[["category", "total_change_pct"]].to_dict(orient="records"),
            "top_falling": summary.tail(3)[["category", "total_change_pct"]].to_dict(orient="records"),
        }
