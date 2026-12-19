"""Preserve existing Berlin discovery slots while handling both DST seasons."""
from datetime import datetime
from zoneinfo import ZoneInfo

SLOTS = {'45 13 * * 1-5': [['US', '15:50', 'CEST']], '05 14 * * 1-5': [['US', '16:10', 'CEST'], ['EU', '15:10', 'CET']], '40 14 * * 1-5': [['US', '16:45', 'CEST']], '25 15 * * 1-5': [['US', '17:30', 'CEST']], '10 19 * * 1-5': [['US', '21:15', 'CEST']], '45 14 * * 1-5': [['US', '15:50', 'CET']], '05 15 * * 1-5': [['US', '16:10', 'CET']], '40 15 * * 1-5': [['US', '16:45', 'CET']], '25 16 * * 1-5': [['US', '17:30', 'CET']], '10 20 * * 1-5': [['US', '21:15', 'CET']], '15 7 * * 1-5': [['EU', '09:20', 'CEST']], '15 9 * * 1-5': [['EU', '11:20', 'CEST']], '05 13 * * 1-5': [['EU', '15:10', 'CEST']], '35 15 * * 1-5': [['EU', '17:40', 'CEST']], '15 8 * * 1-5': [['EU', '09:20', 'CET']], '15 10 * * 1-5': [['EU', '11:20', 'CET']], '35 16 * * 1-5': [['EU', '17:40', 'CET']]}


def decision(cron, market, now):
    if not cron or cron == "0 12 * * *":
        return {"enabled": True, "scheduled": False, "wait_seconds": 0}
    local = now.astimezone(ZoneInfo("Europe/Berlin"))
    season = "CEST" if local.utcoffset().total_seconds() == 7200 else "CET"
    for expected_market, target, expected_season in SLOTS.get(cron, []):
        if expected_market != market or expected_season != season:
            continue
        hour, minute = map(int, target.split(":"))
        seconds = (local.replace(hour=hour, minute=minute, second=0, microsecond=0)-local).total_seconds()
        return {"enabled": seconds >= -12600, "scheduled": True,
                "wait_seconds": seconds if 0 < seconds <= 900 else 0}
    return {"enabled": False, "scheduled": False, "wait_seconds": 0}
