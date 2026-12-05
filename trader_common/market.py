"""Market profiles, symbols and regular-session calendars."""

import datetime as _dt
import re


class MarketError(ValueError):
    pass


PROFILES = {
    "us": {"id": "us", "label": "US (NYSE/NASDAQ)", "currency": "USD", "timezone": "America/New_York", "open": "09:30", "close": "16:00", "exchanges": ("NYSE", "NASDAQ")},
    "nse": {"id": "nse", "label": "India (NSE)", "currency": "INR", "timezone": "Asia/Kolkata", "open": "09:15", "close": "15:30", "exchanges": ("NSE",)},
    "bse": {"id": "bse", "label": "India (BSE)", "currency": "INR", "timezone": "Asia/Kolkata", "open": "09:15", "close": "15:30", "exchanges": ("BSE",)},
}

# NSE capital-market trading holidays, official circular NSE/CMTR/71775.
# BSE uses the same conservative regular-equity closure calendar until a
# separately versioned BSE calendar is supplied. Unknown Indian years fail closed.
INDIA_2026_HOLIDAYS = {
    "2026-01-26": "Republic Day", "2026-03-03": "Holi", "2026-03-26": "Shri Ram Navami",
    "2026-03-31": "Mahavir Jayanti", "2026-04-03": "Good Friday", "2026-04-14": "Ambedkar Jayanti",
    "2026-05-01": "Maharashtra Day", "2026-05-28": "Bakri Id", "2026-06-26": "Muharram",
    "2026-09-14": "Ganesh Chaturthi", "2026-10-02": "Mahatma Gandhi Jayanti", "2026-10-20": "Dussehra",
    "2026-11-10": "Diwali-Balipratipada", "2026-11-24": "Guru Nanak Jayanti", "2026-12-25": "Christmas",
}
US_SYMBOL = re.compile(r"^[A-Z]{1,5}(?:[.-][A-Z]{1,2})?$")
INDIA_SYMBOL = re.compile(r"^[A-Z0-9&-]{1,30}(?:\.(?:NS|BO))?$")


def profile(value=None):
    key = str(value or "us").strip().lower()
    if key in ("usa", "nyse", "nasdaq"):
        key = "us"
    if key in ("india", "in"):
        key = "nse"
    if key not in PROFILES:
        raise MarketError("market must be one of us, nse or bse")
    return dict(PROFILES[key])


def profile_from_config(config):
    p = profile((config or {}).get("market", "us"))
    currency = str((config or {}).get("currency", p["currency"])).upper()
    if currency != p["currency"]:
        raise MarketError("market %s requires currency %s, not %s" % (p["id"], p["currency"], currency))
    return p


def normalize_symbol(value, market="us"):
    p, sym = profile(market), str(value or "").strip().upper()
    if p["id"] == "us":
        if not US_SYMBOL.match(sym):
            raise MarketError("invalid US symbol %r" % value)
        return sym
    if not INDIA_SYMBOL.match(sym):
        raise MarketError("invalid Indian symbol %r" % value)
    suffix = ".NS" if p["id"] == "nse" else ".BO"
    if "." in sym and not sym.endswith(suffix):
        raise MarketError("%s symbols must use the %s suffix" % (p["label"], suffix))
    return sym if "." in sym else sym + suffix


def yahoo_symbol(value, market="us"):
    sym = normalize_symbol(value, market)
    return sym.replace(".", "-") if profile(market)["id"] == "us" else sym


def _time(value):
    return _dt.datetime.strptime(value, "%H:%M").time()


def session(market="us"):
    p = profile(market)
    return _time(p["open"]), _time(p["close"])


def trading_day(day, market="us"):
    p = profile(market)
    if day.weekday() >= 5:
        return False, "weekend"
    if p["id"] in ("nse", "bse"):
        if day.year != 2026:
            return False, "%s holiday calendar is unavailable for %s" % (p["label"], day.year)
        name = INDIA_2026_HOLIDAYS.get(day.isoformat())
        return (False, "%s holiday: %s" % (p["exchanges"][0], name)) if name else (True, "")
    return True, ""  # US modules retain their detailed NYSE calendars.


def to_local(utc, market="us"):
    if profile(market)["id"] in ("nse", "bse"):
        return utc.replace(tzinfo=None) + _dt.timedelta(hours=5, minutes=30)
    year = utc.year
    march, nov = _dt.date(year, 3, 1), _dt.date(year, 11, 1)
    start = march + _dt.timedelta(days=(6 - march.weekday()) % 7 + 7)
    end = nov + _dt.timedelta(days=(6 - nov.weekday()) % 7)
    hour = -4 if _dt.datetime.combine(start, _dt.time(7)) <= utc.replace(tzinfo=None) < _dt.datetime.combine(end, _dt.time(6)) else -5
    return utc.replace(tzinfo=None) + _dt.timedelta(hours=hour)


def local_to_utc(local, market="us"):
    if profile(market)["id"] in ("nse", "bse"):
        return local - _dt.timedelta(hours=5, minutes=30)
    for offset in (-4, -5):
        candidate = local - _dt.timedelta(hours=offset)
        if to_local(candidate, "us") == local:
            return candidate
    return local + _dt.timedelta(hours=5)
