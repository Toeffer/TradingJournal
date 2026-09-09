"""Read-only adapters retaining provider responses for reproducible calculations."""
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

from .market import Instrument, calendar, finalization_at
from .models import identifier, number


def fetch_json(url, headers=None):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 TradingJournal", **(headers or {})})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def yahoo_split_basis(bars, result, instrument, *, fetched_at, requested_end):
    """Recover historical raw closes from explicitly returned split actions.

    Yahoo's Close column is split-adjusted; Adj Close also includes distributions
    and is deliberately unused. Missing action coverage remains uncertain.
    """
    events = result.get("events", {})
    if "splits" not in events or requested_end[:10] <= fetched_at.date().isoformat():
        return False
    actions = []
    for event in events["splits"].values():
        effective = datetime.fromtimestamp(event["date"], calendar(instrument.calendar).tz).date().isoformat()
        if effective > fetched_at.astimezone(calendar(instrument.calendar).tz).date().isoformat():
            continue
        ratio = number(event["numerator"], positive=True) / number(event["denominator"], positive=True)
        actions.append((effective, ratio))
    for bar in bars:
        factor = Decimal(1)
        for effective, ratio in actions:
            if bar["session"] < effective:
                factor /= ratio
        bar["raw_close"] = str(number(bar["close"], positive=True) / factor)
        bar["split_factor"] = str(factor)
    return True


class Alpaca:
    def __init__(self):
        self.headers = {"APCA-API-KEY-ID": os.environ.get("APCA_API_KEY_ID", ""),
                        "APCA-API-SECRET-KEY": os.environ.get("APCA_API_SECRET_KEY", "")}
        if not all(self.headers.values()):
            raise ValueError("Alpaca credentials are unavailable")

    def metadata(self, ticker):
        identifier(ticker)
        raw = fetch_json(f"https://paper-api.alpaca.markets/v2/assets/{quote(ticker)}", self.headers)
        if raw.get("class") != "us_equity":
            raise ValueError("Unsupported Alpaca asset class")
        return Instrument(raw["id"], ticker, "XNYS", "USD", "USD")

    def quote(self, instrument):
        raw = fetch_json(f"https://data.alpaca.markets/v2/stocks/{quote(instrument.ticker)}/trades/latest?feed=iex", self.headers)
        trade = raw["trade"]
        return {"price": str(number(trade["p"], positive=True)), "observed_at": trade["t"],
                "fetched_at": datetime.now(timezone.utc).isoformat(), "quote_unit": "USD", "raw": raw}

    def history(self, instrument, start, end):
        responses = {}
        for adjustment in ("raw", "split"):
            pages, bars, token = [], [], None
            while True:
                params = {"symbols": instrument.ticker, "timeframe": "1Day", "start": start,
                          "end": end, "feed": "iex", "adjustment": adjustment, "limit": 10000}
                if token:
                    params["page_token"] = token
                raw = fetch_json("https://data.alpaca.markets/v2/stocks/bars?" + urlencode(params), self.headers)
                pages.append(raw)
                bars.extend(raw.get("bars", {}).get(instrument.ticker, []))
                token = raw.get("next_page_token")
                if not token:
                    break
            responses[adjustment] = {"pages": pages, "bars": bars}
        raw_bars = {b["t"]: b for b in responses["raw"]["bars"]}
        fetched = datetime.now(timezone.utc)
        bars = []
        for b in responses["split"]["bars"]:
            if b["t"] not in raw_bars:
                continue
            session = b["t"][:10]
            bars.append({"session": session, **{k: str(b[v]) for k, v in
                         (("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("volume", "v"))},
                         "raw_close": str(raw_bars[b["t"]]["c"]),
                         "completed": fetched >= finalization_at(session, instrument.calendar)})
        return {"provider": "alpaca", "instrument_id": instrument.instrument_id, "quote_unit": "USD",
                "fetched_at": fetched.isoformat(), "adjustment": "split",
                "adjustment_evidence": "paired_raw_and_split_bars", "bars": bars, "raw": responses}


class Yahoo:
    def chart(self, ticker, start=None, end=None):
        identifier(ticker)
        params = {"interval": "1d", "events": "splits", "range": "6mo"}
        if start and end:
            params = {"interval": "1d", "events": "splits",
                      "period1": int(datetime.fromisoformat(start).replace(tzinfo=timezone.utc).timestamp()),
                      "period2": int(datetime.fromisoformat(end).replace(tzinfo=timezone.utc).timestamp())}
        raw = fetch_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ticker)}?{urlencode(params)}")
        return raw, raw["chart"]["result"][0]

    def metadata(self, ticker):
        _, result = self.chart(ticker)
        meta = result["meta"]
        if meta.get("exchangeName") not in {"GER", "LSE"}:
            raise ValueError("Yahoo exchange identity is unsupported or missing")
        unit = meta["currency"]
        return Instrument(f"yahoo:{meta['exchangeName']}:{ticker}", ticker,
                          "XETR" if meta["exchangeName"] == "GER" else "XLON",
                          unit, "GBP" if unit == "GBp" else unit)

    def quote(self, instrument):
        raw, result = self.chart(instrument.ticker)
        meta = result["meta"]
        return {"price": str(number(meta["regularMarketPrice"], positive=True)),
                "observed_at": datetime.fromtimestamp(meta["regularMarketTime"], timezone.utc).isoformat(),
                "fetched_at": datetime.now(timezone.utc).isoformat(), "quote_unit": meta["currency"], "raw": raw}

    def history(self, instrument, start, end):
        raw, result = self.chart(instrument.ticker, start, end)
        arrays = result["indicators"]["quote"][0]
        now = datetime.now(timezone.utc)
        bars = []
        for i, ts in enumerate(result.get("timestamp", [])):
            session = datetime.fromtimestamp(ts, calendar(instrument.calendar).tz).date().isoformat()
            if any(arrays.get(k, [None] * (i+1))[i] is None for k in ("open", "high", "low", "close", "volume")):
                continue
            bars.append({"session": session, **{k: str(arrays[k][i]) for k in ("open", "high", "low", "close", "volume")},
                         "completed": now >= finalization_at(session, instrument.calendar)})
        adjustment_problem = None
        try:
            established = yahoo_split_basis(bars, result, instrument, fetched_at=now, requested_end=end)
        except (ValueError, KeyError, TypeError) as exc:
            established = False
            adjustment_problem = str(exc)
        return {"provider": "yahoo", "instrument_id": instrument.instrument_id,
                "quote_unit": result["meta"]["currency"], "fetched_at": now.isoformat(),
                "adjustment": "split" if established else "uncertain",
                "adjustment_evidence": "yahoo_split_adjusted_close_and_explicit_split_actions" if established else None,
                "adjustment_problem": adjustment_problem,
                "splits": result.get("events", {}).get("splits", {}), "bars": bars, "raw": raw}
