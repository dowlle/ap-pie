"""Anonymous CTR lap intake and a signed-in, read-only quarantine view."""

from functools import wraps
import json
from pathlib import Path
import re
from ctr_relic_format import decode_relic, receipt
import threading
import time

from flask import Blueprint, g, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, RequestEntityTooLarge

import config
from ctr_lap_format import InvalidLap, MAX_BODY, decode_submission
from ctr_lap_spool import LapSpool
from request_ip import client_ip


bp = Blueprint("ctr_lap_uploads", __name__)
PATH = "/api/ctr/lap-uploads/v1"
MEDIA_TYPE = "application/vnd.ctr.lap-upload"
CONSENT = "1"
BEARER = re.compile(r"Bearer ([0-9a-f]{64})")


class AttemptLimit:
    """Cheap per-worker gate. Durable accepted-batch limits live in the spool."""

    def __init__(self):
        self.lock = threading.Lock()
        self.window = -1
        self.attempts = 0
        self.keys = {}
        self.addresses = {}

    def allow(self, key, address):
        window = int(time.monotonic()) // 60
        with self.lock:
            if window != self.window:
                self.window = window
                self.attempts = 0
                self.keys.clear()
                self.addresses.clear()
            key_attempts = self.keys.get(key, 0)
            address_attempts = self.addresses.get(address, 0)
            if self.attempts >= 120 or key_attempts >= 10 or address_attempts >= 20:
                return False
            self.attempts += 1
            self.keys[key] = key_attempts + 1
            self.addresses[address] = address_attempts + 1
            return True


attempt_limit = AttemptLimit()


@bp.after_request
def keep_private(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


RELIC = "/api/ctr/relic-uploads/v1"


def _spool(relic=False):
    base = LapSpool(config.CTR_LAP_SPOOL, config.CTR_LAP_HMAC_KEY)
    if not relic:
        return base
    directory = base.directory / "relic-v1"
    if directory.is_symlink():
        raise ValueError("Invalid directory")
    return LapSpool(directory, base.fingerprint("relic", "v1"), relic=True)


def _reviewer_only(view):
    @wraps(view)
    def verify(*args, **kwargs):
        if not config.FEATURES["ctr_relic_uploads" if request.path.startswith(RELIC) else "ctr_lap_uploads"]:
            return jsonify(code="unavailable"), 404
        user = g.get("user")
        if not user:
            return jsonify(code="sign_in"), 401
        discord_id = str(user.get("discord_id") or "")
        if not discord_id or (discord_id != config.OWNER_DISCORD_ID and discord_id not in config.CTR_LAP_REVIEWERS):
            return jsonify(code="reviewer_required"), 403
        return view(*args, **kwargs)
    return verify


@bp.post(PATH)
def receive():
    return _receive(False)


@bp.post(RELIC)
def receive_relic():
    return _receive(True)


def _receive(relic):
    if not config.FEATURES["ctr_relic_uploads" if relic else "ctr_lap_uploads"]:
        return jsonify(code="unavailable"), 404
    key = BEARER.fullmatch(request.headers.get("Authorization", ""))
    if not key:
        return jsonify(code="upload_key_required"), 401
    if request.headers.get("X-CTR-Relic-Consent" if relic else "X-CTR-Lap-Consent") != CONSENT:
        return jsonify(code="consent_required"), 400
    if (request.content_type != ("application/json" if relic else MEDIA_TYPE) or request.headers.get("Content-Encoding") or request.args):
        return jsonify(code="unsupported_request"), 415
    length = request.content_length
    if length is None:
        return jsonify(code="content_length_required"), 411
    if length > (8192 if relic else MAX_BODY):
        return jsonify(code="too_large"), 413
    try:
        spool = _spool(relic)
        address = client_ip()
        if not attempt_limit.allow(spool.fingerprint("attempt-key", key[1]),
                                   spool.fingerprint("attempt-network", address)):
            return jsonify(code="rate_limited"), 429
        body = request.stream.read(length)
        if len(body) != length:
            return jsonify(code="incomplete_upload"), 400
        if relic:
            row = decode_relic(body)
            body = json.dumps(row, sort_keys=True, separators=(",", ":")).encode("ascii")
            laps = [receipt(row)]
        else:
            laps = decode_submission(body)
        code, identifier = spool.store(body, laps, key[1], address, CONSENT)
    except InvalidLap as error:
        return jsonify(code=str(error)), 422
    except RequestEntityTooLarge:
        return jsonify(code="too_large"), 413
    except BadRequest:
        return jsonify(code="incomplete_upload"), 400
    except (OSError, ValueError):
        return jsonify(code="unavailable"), 503
    if code == "rate_limited":
        return jsonify(code=code), 429
    if code == "queue_full":
        return jsonify(code=code), 503
    if code == "duplicate_laps":
        return jsonify(code=code), 409
    return jsonify(code=code, receipt=identifier), 201 if code == "queued" else 200


@bp.get(RELIC + "/review")
@_reviewer_only
def relic_review():
    try:
        spool = _spool(True)
        with spool.locked():
            records, bad, _ = spool.receipts(int(time.time()))
            rows = []
            for item in records:
                sample = decode_relic(spool._checked_body(item))
                sample.pop("attempt")
                rows.append(dict(receipt=item["id"], sample=sample))
        return jsonify(records=rows, damaged=bad)
    except (OSError, ValueError):
        return jsonify(code="unavailable"), 503


@bp.get(PATH + "/review")
@_reviewer_only
def review():
    try:
        spool = _spool()
        with spool.locked():
            records, bad, _ = spool.receipts(int(time.time()))
        records.sort(key=lambda row: row["received_at"], reverse=True)
    except (OSError, ValueError):
        return jsonify(code="unavailable"), 503
    return render_template("ctr_lap_review.html", records=records, laps=None, bad=bad)


@bp.get(PATH + "/review/<identifier>")
@_reviewer_only
def review_item(identifier):
    try:
        body = _spool().read(identifier)
        if body is None:
            return jsonify(code="unknown_receipt"), 404
        laps = decode_submission(body)
    except (OSError, ValueError):
        return jsonify(code="unavailable"), 503
    for lap in laps:
        x, z = zip(*lap["points"])
        lap["view_box"] = f"{min(x)-40} {min(z)-40} {max(x)-min(x)+80} {max(z)-min(z)+80}"
        lap["polyline"] = " ".join(f"{px},{pz}" for px, pz in (*lap["points"], lap["points"][0]))
    return render_template("ctr_lap_review.html", records=None, laps=laps)
