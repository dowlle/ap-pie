"""Bounded reader for the CTR lap intake wire format.

The result is a quarantine receipt. No native parser, image input, archive,
or game execution is involved.
"""

import hashlib
import math
import re
import struct


MIN_LAPS = 1
MAX_LAPS = 7
HEADER_SIZE = 128
DIRECTORY_SIZE = 32
TRAILER_SIZE = 8
NODE_SIZE = 20
MAX_NODES = 1024
MAX_LAP = HEADER_SIZE + DIRECTORY_SIZE + TRAILER_SIZE + MAX_NODES * (NODE_SIZE + 4)
MAX_BODY = 8 + MAX_LAPS * (4 + MAX_LAP)


class InvalidLap(ValueError):
    pass


def _require(condition, reason):
    if not condition:
        raise InvalidLap(reason)


def _padded_text(field, limit):
    text, delimiter, padding = field.partition(b"\0")
    _require(len(text) <= limit and (not delimiter or not any(padding)), "invalid_text")
    return text


def _fnv64(data):
    value = 0xCBF29CE484222325
    for byte in data:
        value = ((value ^ byte) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return value


def _geometry(points):
    x, y, z = (tuple(axis) for axis in zip(*points))
    travel = sum(math.hypot(x[i + 1] - x[i], z[i + 1] - z[i]) for i in range(len(x) - 1))
    wx, wy, wz = x[0] - x[-1], y[0] - y[-1], z[0] - z[-1]
    closure = math.hypot(wx, wz)
    _require(travel + closure >= 4000 and closure <= max(500, 2 * travel / (len(x) - 1)), "open_lap")
    sx, sy, sz = ((axis[-1] - axis[-2] + axis[1] - axis[0]) / 2 for axis in (x, y, z))
    step = math.hypot(sx, sz)
    _require(step >= 0.0001, "unsafe_seam")
    along = (wx * sx + wz * sz) / step
    lateral = (-wx * sz + wz * sx) / step
    target = max(step * 0.5, min(step * 1.5, along))
    _require(math.hypot(along - target, lateral, wy - sy) <= 1000, "unsafe_seam")


def _decode_lap(wire):
    _require(HEADER_SIZE + DIRECTORY_SIZE + TRAILER_SIZE <= len(wire) <= MAX_LAP, "bad_size")
    _require(struct.unpack_from("<4sHHI", wire) == (b"NAV2", 3, HEADER_SIZE, len(wire)), "bad_header")
    _require(wire[85:88] == bytes((1, NODE_SIZE, 0)) and wire[84] <= 3, "bad_header")
    _require(struct.unpack_from("<I", wire, 88)[0] in (0, 1) and wire[92:100] == b"\0" * 4 + b"\1\0\0\0", "bad_header")
    uuid = wire[100:116]
    revision = struct.unpack_from("<I", wire, 116)[0]
    _require(any(uuid) and revision and not any(wire[120:HEADER_SIZE]), "bad_identity")
    client_version = _padded_text(wire[16:48], 32)
    _require(re.fullmatch(rb"[A-Za-z0-9.+_-]*", client_version), "invalid_version")
    name = _padded_text(wire[48:80], 24)
    _require(name == name.strip() and re.fullmatch(rb"[ -~]{1,24}", name), "invalid_name")
    count, frames, samples, nodes_at, stamps_at, clean, shortcut, lane, reserved, masks, turbos, tail = (
        struct.unpack_from("<IIIIIBBBBHHI", wire, HEADER_SIZE)
    )
    _require(16 <= count <= MAX_NODES and 16 <= frames <= 9000 and samples == frames, "invalid_samples")
    _require(clean == 1 and shortcut in (0, 2) and lane == reserved == tail == 0, "ineligible_lap")
    _require(nodes_at == HEADER_SIZE + DIRECTORY_SIZE and stamps_at == nodes_at + count * NODE_SIZE
             and stamps_at + count * 4 + TRAILER_SIZE == len(wire), "invalid_offsets")
    _require(_fnv64(wire[:-TRAILER_SIZE]) == struct.unpack_from("<Q", wire, len(wire) - TRAILER_SIZE)[0], "bad_checksum")

    points = []
    checkpoints = set()
    for offset in range(nodes_at, stamps_at, NODE_SIZE):
        points.append(struct.unpack_from("<hhh", wire, offset))
        flags, change = struct.unpack_from("<HH", wire, offset + 14)
        _require(flags & 0x4000 == 0 and change == 0x7FFF, "unsafe_node")
        checkpoints.add(wire[offset + 18])
    _require(len(checkpoints) > 1, "unsafe_checkpoint")
    stamps = struct.unpack_from(f"<{count}I", wire, stamps_at)
    _require(stamps[0] == 0 and stamps[-1] < frames and all(a <= b for a, b in zip(stamps, stamps[1:])), "invalid_timestamps")
    _geometry(points)
    flags = []
    for i, (x, y, z) in enumerate(points):
        px, py, pz = points[i-1]
        nx, _, nz = points[(i+1) % count]
        left, right = math.hypot(x-px, z-pz), math.hypot(nx-x, nz-z)
        if left < 1:
            flags.append(f"Repeated position at {i}")
        elif abs(y-py) > max(300, left * 2):
            flags.append(f"Height change at {i}")
        if left * right and (x-px)*(nx-x) + (z-pz)*(nz-z) < -0.5 * left * right:
            flags.append(f"Sharp turn at {i}")

    return {
        "track_uuid": uuid.hex(), "revision": revision, "driver": name.decode("ascii"),
        "client_version": client_version.decode("ascii"), "frames": frames, "shortcut": shortcut,
        "mask_fires": masks, "turbo_fires": turbos,
        "payload_sha256": hashlib.sha256(wire[nodes_at:-TRAILER_SIZE]).hexdigest(),
        "warnings": flags[:24], "warning_count": len(flags),
        "points": [(x, z) for x, _, z in points],
    }


def decode_submission(body):
    _require(8 <= len(body) <= MAX_BODY and body[:4] == b"CTL1" and body[5:8] == b"\0" * 3, "bad_envelope")
    count = body[4]
    _require(MIN_LAPS <= count <= MAX_LAPS, "lap_count")
    offset = 8
    laps = []
    for _ in range(count):
        _require(offset + 4 <= len(body), "bad_envelope")
        size, = struct.unpack_from("<I", body, offset)
        offset += 4
        _require(size <= MAX_LAP and offset + size <= len(body), "bad_envelope")
        laps.append(_decode_lap(body[offset:offset + size]))
        offset += size
    _require(offset == len(body), "bad_envelope")
    identities = {(lap["track_uuid"], lap["revision"], lap["driver"]) for lap in laps}
    _require(len(identities) == 1, "mixed_recordings")
    _require(len({lap["payload_sha256"] for lap in laps}) == count, "duplicate_laps")
    return laps
