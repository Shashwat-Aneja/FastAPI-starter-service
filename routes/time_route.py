import re
from datetime import datetime, timedelta, timezone

from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/time", tags=["Time"])


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@router.get("/now")
def get_current_time():
    return {"current_time": utc_now().isoformat().replace("+00:00", "Z")}


def _unix_microseconds(instant):
    delta = instant - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


@router.get("/timestamp")
def get_timestamp():
    return {"timestamp": _unix_microseconds(utc_now()) // 1_000_000}


@router.get("/timestamp-ms")
def get_timestamp_ms():
    """Return the current Unix timestamp in milliseconds for JavaScript clients."""
    instant = utc_now()
    return _unix_microseconds(instant) // 1000


@router.get("/formatted")
def get_formatted_time():
    return {"formatted_time": utc_now().strftime("%Y-%m-%d %H:%M:%S UTC")}


@router.get("/zone")
def get_zoned_time(name: str = Query(default="UTC", min_length=1, max_length=100)):
    """Convert the same UTC instant to a named IANA timezone."""
    try:
        zone = ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        raise HTTPException(status_code=422, detail="Unknown IANA timezone.")
    return {"timezone": name, "current_time": utc_now().astimezone(zone).isoformat()}


@router.get("/convert")
def convert_time(instant: str = Query(..., min_length=1, max_length=100), name: str = Query(default="UTC", min_length=1, max_length=100)):
    """Convert an offset-aware ISO 8601 instant to an IANA time zone."""
    try:
        value = instant.strip()
        # fromisoformat normalizes out-of-range offset minutes/seconds.
        # Reject those spellings rather than silently shifting the instant.
        offset = re.search(r"[+-]([0-9]{2})(?::?([0-9]{2}))?(?::?([0-9]{2}))?(?:[.,][0-9]+)?$", value)
        if offset and (int(offset[1]) >= 24 or any(int(v) >= 60 for v in offset.groups()[1:] if v)):
            raise ValueError("Invalid numeric offset")
        # Python versions before 3.11 require colon-separated offsets.
        if offset and re.fullmatch(r"[+-](?:[0-9]{2}|[0-9]{4}|[0-9]{6})", offset[0]):
            hours, minutes, seconds = offset.groups()
            value = value[:offset.start()] + offset[0][0] + hours + ":" + (minutes or "00")
            if seconds:
                value += ":" + seconds
        parsed = datetime.fromisoformat(_pad_fraction(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("An explicit UTC or numeric offset is required")
        zone = ZoneInfo(name)
        result = parsed.astimezone(zone)
    except (ValueError, OverflowError, ZoneInfoNotFoundError):
        raise HTTPException(status_code=422, detail="Provide a supported offset-aware instant and IANA timezone.")
    return {"timezone": name, "current_time": result.isoformat()}


_WALL = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"


def _pad_fraction(value):
    """Older fromisoformat versions only accept three or six digits."""
    return re.sub(r"(T[0-9]{2}:[0-9]{2}:[0-9]{2}\.)([0-9]{1,6})(?=Z|[+-]|$)",
                  lambda m: m[1] + m[2].ljust(6, "0"), value)


def _as_utc(value):
    try:
        if not re.fullmatch(_WALL + r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value):
            raise ValueError
        return datetime.fromisoformat(_pad_fraction(value).replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise HTTPException(status_code=422, detail="Provide an ISO timestamp with seconds and a UTC offset.")


@router.get("/elapsed")
def elapsed(start: str, end: str):
    """Measure elapsed time independently of local clock changes."""
    return {"microseconds": _unix_microseconds(_as_utc(end)) - _unix_microseconds(_as_utc(start))}


@router.get("/epoch")
def epoch(instant: str):
    """Encode an explicit instant without floating-point Unix time."""
    return {"microseconds": str(_unix_microseconds(_as_utc(instant)))}


def _zoned_result(utc, name):
    try:
        return {"timezone": name, "instant": utc.astimezone(ZoneInfo(name)).isoformat()}
    except (ZoneInfoNotFoundError, ValueError, OverflowError, OSError):
        raise HTTPException(status_code=422, detail="Unsupported timezone or local timestamp.")


def _duration(value):
    if not re.fullmatch(r"-?[0-9]{1,18}", value):
        raise HTTPException(status_code=422, detail="Provide integer microseconds with up to 18 digits.")
    return timedelta(microseconds=int(value))


@router.get("/from-epoch")
def from_epoch(microseconds: str, name: str = Query("UTC", min_length=1, max_length=100)):
    try:
        utc = datetime(1970, 1, 1, tzinfo=timezone.utc) + _duration(microseconds)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Unix timestamp outside supported range.")
    return _zoned_result(utc, name)


@router.get("/resolve-local")
def resolve_local(local: str, name: str = Query(..., min_length=1, max_length=100), fold: str = Query(None)):
    """Validate both possible offsets by round-tripping through UTC."""
    try:
        if not re.fullmatch(_WALL, local) or fold not in (None, "0", "1"):
            raise ValueError
        wall = datetime.fromisoformat(_pad_fraction(local))
        zone = ZoneInfo(name)
        candidates = {}
        for choice in (0, 1):
            utc = wall.replace(tzinfo=zone, fold=choice).astimezone(timezone.utc)
            back = utc.astimezone(zone)
            if back.replace(tzinfo=None) == wall and back.fold == choice:
                candidates[str(choice)] = utc
    except (ValueError, ZoneInfoNotFoundError, OverflowError, OSError):
        raise HTTPException(status_code=422, detail="Invalid local timestamp, timezone or fold.")
    if len(candidates) > 1 and fold is None:
        raise HTTPException(status_code=422, detail="Ambiguous local time. Select fold 0 or 1.")
    if (fold or "0") not in candidates:
        raise HTTPException(status_code=422, detail="Local time or selected fold does not exist.")
    return {"utc": candidates[fold or "0"].isoformat()}


@router.get("/shift")
def shift(instant: str, microseconds: str, name: str = Query("UTC", min_length=1, max_length=100)):
    try:
        shifted = _as_utc(instant) + _duration(microseconds)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Shifted instant outside supported range.")
    return _zoned_result(shifted, name)


@router.get("/overlap")
def overlap(start: str, end: str, other_start: str, other_end: str):
    """Intersect [start, end) intervals on the UTC timeline."""
    a, b, c, d = map(_as_utc, (start, end, other_start, other_end))
    if a > b or c > d:
        raise HTTPException(status_code=422, detail="An interval ends before it starts.")
    low, high = max(a, c), min(b, d)
    if high <= low:
        return {"start": None, "end": None, "microseconds": "0"}
    return {"start": low.isoformat(), "end": high.isoformat(),
            "microseconds": str(_unix_microseconds(high) - _unix_microseconds(low))}


@router.get("/bucket")
def bucket(instant: str, seconds: int = Query(..., ge=1, le=86400)):
    """Return inclusive start and exclusive end, even before 1970."""
    utc = _as_utc(instant)
    remainder = _unix_microseconds(utc) % (seconds * 1_000_000)
    try:
        start = utc - timedelta(microseconds=remainder)
        end = start + timedelta(seconds=seconds)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Bucket exceeds datetime range.")
    return {"start": start.isoformat(), "end": end.isoformat()}


def _local_instant(instant, name):
    try:
        return _as_utc(instant).astimezone(ZoneInfo(name))
    except (ZoneInfoNotFoundError, ValueError, OverflowError, OSError):
        raise HTTPException(status_code=422, detail="Unsupported timezone or local date.")


@router.get("/local-calendar")
def local_calendar(instant: str, name: str = Query("UTC", min_length=1, max_length=100)):
    day = _local_instant(instant, name).date()
    year, week, weekday = day.isocalendar()
    return {"date": day.isoformat(), "iso_year": year, "iso_week": week,
            "iso_weekday": weekday, "day_of_year": day.timetuple().tm_yday}


@router.get("/zone-info")
def zone_info(instant: str, name: str = Query(..., min_length=1, max_length=100)):
    local = _local_instant(instant, name)
    return {"local": local.isoformat(), "abbreviation": local.tzname(),
            "offset_seconds": int(local.utcoffset().total_seconds()),
            "dst_seconds": int(local.dst().total_seconds()), "fold": local.fold}


@router.get("/calendar-days")
def calendar_days(start: str, end: str, name: str = Query("UTC", min_length=1, max_length=100)):
    first = _local_instant(start, name).date()
    last = _local_instant(end, name).date()
    return {"days": (last - first).days}


@router.get("/shift-months")
def shift_months(day: str, months: int = Query(..., ge=-120000, le=120000)):
    from calendar import monthrange
    from datetime import date
    try:
        value = date.fromisoformat(day)
        if value.isoformat() != day:
            raise ValueError
        year, index = divmod(value.year * 12 + value.month - 1 + months, 12)
        final_day = min(value.day, monthrange(year, index + 1)[1])
        return {"date": date(year, index + 1, final_day).isoformat()}
    except (ValueError, OverflowError):
        raise HTTPException(status_code=422, detail="Invalid input or resulting date.")


def _merged_intervals(starts, ends):
    if len(starts) != len(ends) or not 1 <= len(starts) <= 500:
        raise HTTPException(status_code=422, detail="Provide 1–500 paired starts and ends.")
    merged = []
    for a, b in sorted((_as_utc(a), _as_utc(b)) for a, b in zip(starts, ends)):
        if b < a:
            raise HTTPException(status_code=422, detail="Interval ends before it starts.")
        if a == b:
            continue
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    return merged


def _interval_report(intervals):
    total = sum(_unix_microseconds(b) - _unix_microseconds(a) for a, b in intervals)
    return {"microseconds": str(total), "intervals": [
        {"start": a.isoformat(), "end": b.isoformat()} for a, b in intervals]}


@router.get("/coverage")
def coverage(starts: list[str] = Query(...), ends: list[str] = Query(...)):
    return _interval_report(_merged_intervals(starts, ends))


@router.get("/gaps")
def gaps(start: str, end: str, starts: list[str] = Query(...), ends: list[str] = Query(...)):
    cursor, stop = _as_utc(start), _as_utc(end)
    if cursor > stop:
        raise HTTPException(status_code=422, detail="Window ends before it starts.")
    free = []
    for a, b in _merged_intervals(starts, ends):
        if a >= stop:
            break
        if cursor < a:
            free.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < stop:
        free.append((cursor, stop))
    return _interval_report(free)
