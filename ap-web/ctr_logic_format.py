"""Strict CTR pickup evidence. No free text, inputs, names or room context."""

from collections import Counter
import json
import re

from ctr_lap_format import InvalidLap


IDENTITY = ("track", "revision", "family", "ordinal", "seat", "location", "rules")
CONTEXT = ("reason", "logic", "required", "boost", "active", "speed", "accel",
           "turn", "racer", "mode", "difficulty", "mask")
FIELDS = set(IDENTITY + CONTEXT + ("count",))
FAMILIES = ("", "AP box", "Weapon crate", "Wumpa crate", "Loose fruit", "CTR letter")
BUCKETS = ("In logic", "Out of logic", "Cannot reach", "Easier", "Other")
# Native level IDs (AP_Discord_LevelName), independent of adventure pad order.
RETAIL = ("Dingo Canyon", "Dragon Mines", "Blizzard Bluff", "Crash Cove",
          "Tiger Temple", "Papu's Pyramid", "Roo's Tubes", "Hot Air Skyway",
          "Sewer Speedway", "Mystery Caves", "Cortex Castle", "N. Gin Labs",
          "Polar Pass", "Oxide Station", "Coco Park", "Tiny Arena",
          "Slide Coliseum", "Turbo Track")


def _require(ok):
    if not ok:
        raise InvalidLap("invalid_logic")


def _unique(items):
    result = dict(items)
    _require(len(result) == len(items))
    return result


def _integer(value, low, high):
    return type(value) is int and low <= value <= high


def decode_logic(body):
    try:
        batch = json.loads(body.decode("ascii"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise InvalidLap("invalid_logic") from None
    _require(type(batch) is dict and set(batch) == {"schema", "installation", "retry", "reports"})
    _require(_integer(batch["schema"], 1, 1))
    for key in ("installation", "retry"):
        _require(type(batch[key]) is str and re.fullmatch("[0-9a-f]{32}", batch[key]))
    rows = batch["reports"]
    _require(type(rows) is list and 1 <= len(rows) <= 64)
    for row in rows:
        _require(type(row) is dict and set(row) == FIELDS)
        track, revision = row["track"], row["revision"]
        _require(type(revision) is str and re.fullmatch("retail|[0-9a-f]{64}", revision))
        _require(type(track) is str)
        if revision == "retail":
            _require(re.fullmatch("retail:(?:[0-9]|1[0-7])", track))
        else:
            _require(len(track) <= 64 and re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", track))
        _require(_integer(row["location"], 1, 2**31 - 1))
        _require(_integer(row["family"], 1, 5))
        _require(_integer(row["ordinal"], 1, 65535))
        if row["family"] == 5:
            _require(row["ordinal"] <= 3)
        _require(_integer(row["reason"], 0, 3))
        manual = row["reason"] != 0
        _require(_integer(row["logic"], -1 if manual else 0, 1))
        _require(_integer(row["count"], 1, 1 if manual else 65535))
        _require(_integer(row["seat"], -1, 65536))
        for field in ("rules", *CONTEXT[2:]):
            _require(_integer(row[field], -1, 65535))
    return batch


def summarize(batches):
    """Keep versioned locations and check families separate. No keys reach HTML."""
    groups = {}
    for installation, batch in batches:
        for row in batch:
            identity = tuple(row[field] for field in IDENTITY)
            if identity not in groups:
                groups[identity] = (Counter(), [set() for _ in BUCKETS], Counter())
            counts, seen, detail = groups[identity]
            bucket = row["reason"] + 1 if row["reason"] else 1 - row["logic"]
            counts[bucket] += row["count"]
            seen[bucket].add(installation)
            detail[tuple(row[field] for field in CONTEXT)] += row["count"]

    result = []
    for identity, (counts, seen, detail) in groups.items():
        group = dict(zip(IDENTITY, identity))
        if group["revision"] == "retail":
            name = RETAIL[int(group["track"].split(":")[1])]
            group["track"] = f"{name} ({group['track']})"
        group["family"] = FAMILIES[group["family"]]
        group["totals"] = [(label, counts[i], len(seen[i])) for i, label in enumerate(BUCKETS)]
        group["signals"] = len(set().union(*seen[1:]))
        group["details"] = [dict(zip(CONTEXT, values), count=count) for values, count in sorted(detail.items())]
        result.append(group)
    return sorted(result, key=lambda g: (-g["signals"], str(g["track"]), g["family"], g["ordinal"]))
