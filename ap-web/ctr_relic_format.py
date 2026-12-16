"""One private timing sample. Never accept arbitrary client log text."""
import hashlib
import json
import re
from ctr_lap_format import InvalidLap

BASE = set("schema status retail cortex lev vrm laps fill racer ranks ranks_changed weakened targets ticks_per_second driving frozen unused_freeze penalty clock broken total missed mode behavior interval_ms balanced weights incomplete_hits hits attempt".split())
FINISH = {"final", "bonus", "tiers", "margin"}


def require(ok):
    if not ok:
        raise InvalidLap("invalid_relic")


def integer(v, low=0, high=2**31-1):
    return type(v) is int and low <= v <= high


def vector(v, size, low, high):
    return type(v) is list and len(v) == size and all(integer(x, low, high) for x in v)


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def crate_value(raw, quarter, level):
    bonus = int(quarter < (0, 1, 2, 4, 4, 4)[level]) + int(quarter < (0, 0, 0, 0, 1, 2)[level])
    return min(10, raw + bonus)


def check_finish_clocks(row):
    # The client consumes freeze in whole frames. Without frame lengths
    # we can still bound each clock by the first freeze and total penalties.
    for level, clock in enumerate(row["simulated_clock"]):
        first_freeze = row["driving"]
        penalties = 0
        for tick, _, _, raw, quarter in row["hits"]:
            value = crate_value(raw, quarter, level)
            if value > 0:
                first_freeze = min(first_freeze, tick)
            else:
                penalties -= value * 960
        require(first_freeze <= clock - penalties <= row["driving"])
    require(row["simulated_clock"][row["crate_level"]] == row["clock"])
    require(row["clock"] == row["driving"] - row["frozen"] + row["penalty"])


def decode_relic(body):
    try:
        row = json.loads(body.decode("ascii"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise InvalidLap("invalid_relic") from None
    require(type(row) is dict and row.get("status") in ("finish", "restart", "interrupted"))
    done = row["status"] == "finish"
    progressive = row.get("schema") == 2
    fields = BASE | FINISH if done else BASE
    if progressive:
        fields = fields | {"crate_level", "crate_max", "simulated_clock"}
    require(set(row) == fields)
    require(isinstance(row["attempt"], str) and re.fullmatch("[0-9a-f]{32}", row["attempt"]))
    for field in ("lev", "vrm"):
        require(isinstance(row[field], str) and re.fullmatch("(?:[0-9a-f]{64})?", row[field]))
    for k in ("schema", "ticks_per_second", "clock", "driving", "frozen", "penalty", "unused_freeze"):
        require(integer(row[k]))
    require(row["schema"] in (1, 2) and row["ticks_per_second"] == 960 and row["frozen"] <= row["driving"])
    if progressive:
        require(integer(row["crate_max"], 1, 5) and integer(row["crate_level"], 0, row["crate_max"]))
        clocks = row["simulated_clock"]
        require(vector(clocks, 6, 0, min(2**31 - 1, row["driving"] + 127 * 10 * 960)))
        require(clocks == sorted(clocks, reverse=True))
    for k in ("cortex", "fill", "ranks_changed", "weakened", "balanced", "incomplete_hits"):
        require(integer(row[k], 0, 1))
    require(integer(row["retail"], -1, 17) and integer(row["laps"], 1, 255) and integer(row["racer"], 0, 255))
    custom = row["retail"] == -1 and not row["cortex"]
    require(bool(row["lev"]) == custom and bool(row["vrm"]) == custom)
    require(vector(row["ranks"], 4, -1, 4) and row["ranks"][0] <= 3)
    require(vector(row["targets"], 3, 1, 2**30))
    require(integer(row["mode"], 0, 2) and integer(row["behavior"], 0, 3))
    require(vector(row["weights"], 21, -1, 100000) and vector(row["interval_ms"], 3, 0, 2**31-1))
    require(integer(row["total"], 0, 127) and integer(row["broken"], 0, row["total"]))
    require(integer(row["missed"]) and row["missed"] == row["total"] - row["broken"])
    require(type(row["hits"]) is list and len(row["hits"]) <= 127)
    previous = 0
    penalty = 0
    slots = set()
    for hit in row["hits"]:
        require(type(hit) is list and len(hit) == (5 if progressive else 2)
                and integer(hit[0], previous, row["driving"]) and integer(hit[1], -10, 10))
        if progressive:
            slot, raw, quarter = hit[2:]
            require(integer(slot, 0, row["total"] - 1) and slot not in slots)
            slots.add(slot)
            require(integer(raw, -10, 10) and integer(quarter, 0, 3))
            require(row["mode"] != 0 or 1 <= raw <= 3)
            require(hit[1] == crate_value(raw, quarter, row["crate_level"]))
        previous = hit[0]
        penalty += max(0, -hit[1])*960
    if not row["incomplete_hits"]:
        require(penalty == row["penalty"] and row["broken"] == len(row["hits"]))
        if progressive and done:
            check_finish_clocks(row)
    if done:
        require(integer(row["final"], -9600) and integer(row["bonus"], 0, 9600))
        require(row["clock"] - row["bonus"] == row["final"])
        require(integer(row["tiers"], 0, 7) and vector(row["margin"], 3, -(2**31), 2**31-1))
        require(row["margin"] == [t-row["final"] for t in row["targets"]])
        require(row["tiers"] == sum(1 << i for i,t in enumerate(row["margin"]) if t >= 0))
    return row


def receipt(row):
    # Reuse the locked private storage contract in a separate directory.
    track = f'{row["retail"]}/{row["cortex"]}/{row["lev"]}/{row["vrm"]}'
    return dict(track_uuid=hashlib.sha256(track.encode()).hexdigest()[:32],
                revision=row["schema"], driver="Uncredited",
                payload_sha256=hashlib.sha256(row["attempt"].encode()).hexdigest())
