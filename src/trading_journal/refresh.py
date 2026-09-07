"""Fresh historical finalization for compatibility commands and daily runs."""
from datetime import datetime, timedelta, timezone

from .market import calendar
from .models import number, timestamp
from .outcomes import update
from .providers import Alpaca, Yahoo
from .storage import Store, digest, encode


def refresh(root, *, version="price-v2", recalculate=False, dry_run=False):
    now = datetime.now(timezone.utc)
    with Store(root) as store:
        observations = store.read_json("data/observations.json", [])
        proposals = store.read_csv("data/proposals.csv")[1]
    items, histories, failures = [], {}, []
    for record in observations + proposals:
        if not record.get("calendar") or not record.get("instrument_id"):
            if record.get("observation_id"):
                for horizon in (1, 3, 5, 10, 21):
                    items.append({"observation": record, "history": {}, "horizon": horizon})
            continue
        identity = record["instrument_id"]
        if identity not in histories:
            try:
                provider = Alpaca() if record["calendar"] == "XNYS" else Yahoo()
                instrument = provider.metadata(record["ticker"])
                if instrument.instrument_id != identity:
                    raise ValueError("Current instrument identity differs from recorded identity")
                dates = [str(r.get("session") or r.get("created_at") or r.get("date"))[:10]
                         for r in observations + proposals if r.get("instrument_id") == identity]
                start = (datetime.fromisoformat(min(dates)).date()-timedelta(days=7)).isoformat()
                histories[identity] = provider.history(instrument, start, (now+timedelta(days=1)).date().isoformat())
            except (ValueError, OSError, KeyError) as exc:
                failures.append({"instrument_id": identity, "reason": str(exc)})
                histories[identity] = None
        history = histories[identity]
        if history is None:
            continue
        if record.get("observation_id"):
            items.extend({"observation": record, "history": history, "horizon": horizon} for horizon in (1,3,5,10,21))
        else:
            history = dict(history)
            created = record.get("created_at") or record["date"]
            cal = calendar(record["calendar"])
            day = timestamp(created).astimezone(cal.tz).date().isoformat() if len(created) > 10 else created
            anchor = cal.date_to_session(day, direction="previous").date().isoformat()
            bar = next((b for b in history["bars"] if b["session"] == anchor), {})
            if bar.get("raw_close"):
                history["proposal_factor"] = str(number(bar["close"], positive=True)/number(bar["raw_close"], positive=True))
                history["proposal_factor_session"] = anchor
            items.append({"proposal": record, "history": history})
    payload = {"items": items, "as_of": now.isoformat(), "calculation_version": version}
    if recalculate:
        payload["reason"] = "Historical recalculation with explicit provenance; missing inputs remain unavailable"
    result = update(root, payload, recalculate=recalculate, dry_run=dry_run, key="refresh:"+digest(encode(payload)))
    result["provider_failures"] = failures
    return result
