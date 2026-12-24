#!/usr/bin/env python3
"""Fetch latest QQQ daily OHLCV from Yahoo Finance and update data.json.

Uses only Python standard library modules (no pip install required).
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import urllib.request

SYMBOL = "QQQ"
RANGE = "6mo"
URL = f"https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}?range={RANGE}&interval=1d"
OUT_PATH = pathlib.Path(__file__).resolve().parent.parent / "data.json"


def fetch_sessions() -> list[dict]:
    req = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; qqq-dashboard/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    result = payload["chart"]["result"][0]
    timestamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]

    sessions_by_date: dict[str, dict] = {}
    for i, ts in enumerate(timestamps):
        o = quote["open"][i]
        h = quote["high"][i]
        l = quote["low"][i]
        c = quote["close"][i]
        v = quote["volume"][i]
        if None in (o, h, l, c):
            continue
        date_str = dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).strftime("%Y-%m-%d")
        sessions_by_date[date_str] = {
            "date": date_str,
            "open": round(float(o), 2),
            "high": round(float(h), 2),
            "low": round(float(l), 2),
            "close": round(float(c), 2),
            "volume": int(v) if v is not None else 0,
        }

    return [sessions_by_date[k] for k in sorted(sessions_by_date)]


def main() -> None:
    sessions = fetch_sessions()
    if not sessions:
        raise RuntimeError("No valid QQQ sessions returned from Yahoo Finance.")

    output = {
        "symbol": SYMBOL,
        "name": "Invesco QQQ Trust",
        "updatedAt": dt.datetime.now(tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Yahoo Finance daily chart feed (auto-updated via GitHub Actions)",
        "sessions": sessions,
    }
    OUT_PATH.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {OUT_PATH} with {len(sessions)} sessions (latest: {sessions[-1]['date']}).")


if __name__ == "__main__":
    main()
