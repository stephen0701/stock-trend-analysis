# -*- coding: utf-8 -*-
"""
fetch_prices.py — 抓取追蹤清單 + 大盤(S&P 500)歷史日線
輸出: data/raw/<TICKER>.csv
"""
import os
import argparse
import json
from pathlib import Path
import tempfile
import time
from datetime import date

import pandas as pd
import numpy as np
from price_validation import COLUMNS, normalize, validate_prices
from yahoo_history import restore_history
from trading_session import expected_session, require_session
from watchlist import ANALYSIS_MIN_BARS, STOCKS


def completed_bar(quotes, expected):
    day = normalize(quotes).loc[expected:expected].copy()
    if day.empty:
        raise ValueError(f"No quote for completed session {expected}")
    day[COLUMNS] = validate_prices(day)
    adj = pd.to_numeric(day["Adj Close"], errors="coerce")
    if not np.isfinite(adj).all() or not (adj > 0).all():
        raise ValueError(f"Invalid adjusted close for {expected}")
    day["Adj Close"] = adj
    return day


def repair_yahoo_history(history, latest, expected, records=None):
    """Merge verified OHLCV from the session selected by the exchange calendar."""
    history = normalize(history).loc[:expected].copy()
    latest = completed_bar(latest, expected)
    cols = COLUMNS + ["Adj Close"]
    if latest.index[0] not in history.index:
        # An explicit date-range response can include a session missing from long history.
        history = pd.concat([history, latest]).sort_index()
    else:
        history.loc[latest.index[0], cols] = latest.iloc[0][cols]
    if records:
        history = restore_history(history, records)
    raw = validate_prices(history)
    ratio = pd.to_numeric(history["Adj Close"], errors="coerce") / raw.Close
    if not np.isfinite(ratio).all() or not (ratio > 0).all():
        raise ValueError("Historical adjusted close is invalid")
    raw[COLUMNS[:4]] = raw[COLUMNS[:4]].mul(ratio, axis=0)
    return validate_prices(raw).round(4)

BENCHMARK = "^GSPC"            # S&P 500,存成 GSPC.csv
START = "2005-01-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")


def fetch_yfinance(ticker, expected, verified):
    import yfinance as yf
    end = (pd.Timestamp(expected) + pd.Timedelta(days=1)).date().isoformat()
    history = yf.download(ticker, start=START, end=end, auto_adjust=False, keepna=True, actions=True,
                          progress=False, timeout=20)
    history = normalize(history)
    obj = yf.Ticker(ticker)
    options = dict(auto_adjust=False, actions=True, keepna=True, timeout=20)
    if pd.Timestamp(expected) in history.index:
        try:
            latest = completed_bar(obj.history(period="1d", **options), expected)
        except Exception as error:
            print(f"[{ticker}] Single-day Yahoo response unusable: {error}", flush=True)
            try:
                latest = completed_bar(history, expected)
                print(f"[{ticker}] Using verified historical bar for {expected}", flush=True)
            except ValueError:
                latest = completed_bar(obj.history(start=expected, end=end, **options), expected)
    else:
        latest = completed_bar(obj.history(start=expected, end=end, **options), expected)
    records = verified.setdefault(ticker, {})
    records[expected] = {col: float(latest.iloc[0][col]) for col in COLUMNS}
    return repair_yahoo_history(history, latest, expected, records=records)


def save_verified(path, verified):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(verified, allow_nan=False), encoding="utf-8")
    os.replace(temporary, path)


def fetch_with_retries(fetch, expected, attempts=3, sleep=time.sleep, min_bars=ANALYSIS_MIN_BARS):
    for attempt in range(1, attempts + 1):
        try:
            frame = validate_prices(fetch())
            require_session(frame, expected)
            if len(frame) < min_bars:
                raise ValueError(f"Expected at least {min_bars} valid daily bars")
            return frame
        except Exception as error:
            print(f"Quote attempt {attempt}/{attempts} failed: {error}", flush=True)
            if attempt == attempts:
                raise
            sleep(20 * attempt)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=["yahoo", "tiingo"], default="yahoo")
    parser.add_argument("--output-dir", type=Path, default=Path(RAW_DIR))
    args = parser.parse_args()
    seed = Path(ROOT) / "data" / "yahoo_verified_seed.json"
    verified = json.loads(seed.read_text(encoding="utf-8")) if seed.exists() else {}
    cache_path = args.output_dir / ".cache" / "yahoo_verified.json"
    if cache_path.exists():
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        for ticker, records in cached.items():
            verified.setdefault(ticker, {}).update(records)
    expected = expected_session()
    print(f"Required completed US session: {expected}", flush=True)
    results, status = {}, {}
    for ticker in [*STOCKS, BENCHMARK]:
        source = "yahoo" if ticker == BENCHMARK else args.provider
        if source == "tiingo":
            from tiingo_prices import fetch_tiingo
            fetch = lambda: fetch_tiingo(ticker, START)
        else:
            fetch = lambda: fetch_yfinance(ticker, expected, verified)
        print(f"[{ticker}] Fetching {source} for {expected}", flush=True)
        try:
            min_bars = 2 if ticker == "ANT" else ANALYSIS_MIN_BARS
            df = fetch_with_retries(fetch, expected, min_bars=min_bars)
        finally:
            # Keep verified bars even if historical validation or a later ticker fails.
            save_verified(cache_path, verified)
        name = ticker.replace("^", "")
        results[name] = df
        status[name] = {"source":source, "priceDate":df.index[-1].strftime("%Y-%m-%d")}
        print(f"[{ticker}] {source}: {len(df)} rows; latest {status[name]['priceDate']}")
    if len({s["priceDate"] for s in status.values()}) != 1:
        raise ValueError("Stocks and benchmark have different latest dates; no files replaced")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output_dir) as tmp:
        tmp = Path(tmp)
        for name, df in results.items():
            df.to_csv(tmp / (name + ".csv"))
        (tmp / "price_status.json").write_text(json.dumps(status, allow_nan=False), encoding="utf-8")
        for path in tmp.iterdir():
            os.replace(path, args.output_dir / path.name)
    print("done", date.today())


if __name__ == "__main__":
    main()
