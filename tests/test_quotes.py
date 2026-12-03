import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from fetch_prices import fetch_yfinance, repair_yahoo_history
from trading_session import expected_session
from tiingo_prices import parse_prices, fetch_tiingo

class QuoteTests(unittest.TestCase):
    def setUp(self):
        self.history = pd.DataFrame({"Open":[98.,100.], "High":[102.,105.],
            "Low":[97.,99.], "Close":[100.,np.nan], "Adj Close":[50.,np.nan],
            "Volume":[200.,300.]}, index=pd.to_datetime(["2026-09-21","2026-09-22"]))
        self.day = self.history.tail(1).copy()
        self.day["Close"], self.day["Adj Close"] = 104.,104.
        self.expected = "2026-09-22"

    def repair(self):
        return repair_yahoo_history(self.history, self.day, self.expected)

    def test_real_same_day_repair_and_adjustment(self):
        df=self.repair()
        self.assertEqual(df.Close.tolist(), [50.,104.])
        self.assertEqual(df.Open.tolist(), [49.,100.])
        self.assertEqual(df.Volume.tolist(), [200.,300.])
        self.assertEqual(len(df),2)

    @patch("yfinance.Ticker")
    @patch("yfinance.download")
    def test_invalid_single_day_uses_valid_history(self, download, ticker):
        download.return_value = pd.concat([self.history.iloc[:1], self.day])
        bad = self.day.assign(Close=np.nan)
        ticker.return_value.history.return_value = bad
        verified = {}
        result = fetch_yfinance("LLY", self.expected, verified)
        self.assertEqual(result.Close.iloc[-1], 104.)
        self.assertEqual(verified["LLY"][self.expected]["Close"], 104.)

    @patch("yfinance.Ticker")
    @patch("yfinance.download")
    def test_delayed_run_targets_last_closed_session(self, download, ticker):
        expected = expected_session("2026-09-23T17:00:00Z")
        self.assertEqual(expected, self.expected)
        current = self.day.set_axis(pd.to_datetime(["2026-09-23"])).assign(Close=999.)
        ticker.return_value.history.side_effect = [current, self.day]
        download.return_value = pd.concat([self.history, current])
        result = fetch_yfinance("LLY", expected, {})
        self.assertEqual(result.Close.tolist(), [50., 104.])
        self.assertEqual(download.call_args.kwargs["end"], "2026-09-23")
        self.assertEqual(ticker.return_value.history.call_args.kwargs["start"], expected)

    def test_wrong_date_rejected(self):
        self.day.index = pd.to_datetime(["2026-09-21"])
        with self.assertRaises(ValueError):self.repair()

    def test_incomplete_day_rejected(self):
        self.day["Close"] = np.nan
        with self.assertRaises(ValueError):self.repair()

    def test_interior_gap_not_filled(self):
        self.history.iloc[0,self.history.columns.get_loc("Close")] = np.nan
        with self.assertRaises(ValueError):self.repair()

    def test_tiingo_uses_adjusted_prices(self):
        rows=[{"date":"2026-09-22T00:00:00Z","open":200,"high":220,"low":180,"close":210,
               "adjOpen":100,"adjHigh":110,"adjLow":90,"adjClose":105,"volume":300,"adjVolume":600}]
        df=parse_prices(rows)
        self.assertEqual(df.Close.iloc[0],105)
        self.assertEqual(df.Volume.iloc[0],300)
        rows[0]["adjClose"] = None
        with self.assertRaises(ValueError):parse_prices(rows)

    def test_tiingo_missing_token_does_not_make_request(self):
        with patch("tiingo_prices.load_token",side_effect=ValueError("missing")), patch("tiingo_prices.urlopen") as req:
            with self.assertRaises(ValueError):fetch_tiingo("NVDA")
            req.assert_not_called()

if __name__ == "__main__": unittest.main()
