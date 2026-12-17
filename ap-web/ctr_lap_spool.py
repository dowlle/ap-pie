"""File-backed quarantine for one Linux deployment on a private local volume."""

from contextlib import contextmanager
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import tempfile
import time
import uuid

from ctr_lap_format import MAX_BODY


RETENTION_SECONDS = 30 * 86400
MAX_PENDING = 100
RECEIPT_ID = re.compile(r"[0-9a-f]{32}")
DIGEST = re.compile(r"[0-9a-f]{64}")
PUBLIC_FILES = Path(__file__).parent / "frontend" / "dist"
DRIVER_NAME = re.compile(r"[ -~]{1,24}")


class SpoolUnavailable(OSError):
    pass


def _matches(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value)


def _read_receipt(stream, name):
    row = json.loads(stream.readline(8192))
    if not isinstance(row, dict):
        raise ValueError("Invalid receipt")
    if (
        row.get("id") != name or type(row.get("received_at")) is not int
        or type(row.get("revision")) is not int or not 0 < row["revision"] <= 0xFFFFFFFF
        or not _matches(row.get("track_uuid"), RECEIPT_ID) or not _matches(row.get("driver"), DRIVER_NAME)
        or row["driver"] != row["driver"].strip()
        or not isinstance(row.get("payloads"), list) or not 1 <= len(row["payloads"]) <= 7
        or not all(_matches(value, DIGEST) for value in row["payloads"])
        or not all(_matches(row.get(field), DIGEST) for field in ("body_sha256", "network", "uploader"))
    ):
        raise ValueError("Invalid receipt")
    return row


class LapSpool:
    def __init__(self, directory, secret_hex, kind="lap"):
        self.kind = kind
        if not directory or not re.fullmatch(r"[0-9a-f]{64}", secret_hex):
            raise SpoolUnavailable("A private spool and HMAC key are required")
        configured = Path(os.path.abspath(directory))
        self.directory = configured.resolve()
        public = PUBLIC_FILES.resolve()
        if configured.is_relative_to(PUBLIC_FILES.absolute()) or self.directory.is_relative_to(public):
            raise SpoolUnavailable("The spool cannot be served as a static file")
        self.secret = bytes.fromhex(secret_hex)

    def fingerprint(self, purpose, value):
        return hmac.digest(self.secret, f"{purpose}\0{value}".encode(), "sha256").hex()

    def child(self, kind):
        if kind not in ("logic", "relic"):
            raise ValueError("Invalid contribution type")
        directory = self.directory / f"{kind}-v1"
        if directory.is_symlink():
            raise ValueError("Invalid directory")
        return LapSpool(directory, self.fingerprint(kind, "v1"), kind)

    @contextmanager
    def locked(self):
        # A Linux-only backend. Leave the feature off on unsupported hosts.
        try:
            import fcntl
        except ImportError as error:
            raise SpoolUnavailable("Spool locking is unavailable") from error
        if not self.directory.is_dir() or self.directory.stat().st_mode & 0o077:
            raise SpoolUnavailable("The spool must be a private directory")
        lock = os.open(self.directory / ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        with os.fdopen(lock, "rb") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield

    def _sync_directory(self):
        fd = os.open(self.directory, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def _checked_body(self, receipt):
        with (self.directory / receipt["id"]).open("rb") as stream:
            stored = _read_receipt(stream, receipt["id"])
            body = stream.read(MAX_BODY + 1)
        if stored != receipt or len(body) > MAX_BODY or hashlib.sha256(body).hexdigest() != receipt["body_sha256"]:
            raise SpoolUnavailable("Quarantine record failed its checksum")
        return body

    def receipts(self, now):
        """Return current records, unreadable records, and the total on disk."""
        result = []
        bad = total = 0
        for path in self.directory.iterdir():
            if not RECEIPT_ID.fullmatch(path.name):
                continue
            total += 1
            try:
                if path.is_symlink() or not path.is_file():
                    raise ValueError("Invalid receipt path")
                with path.open("rb") as stream:
                    receipt = _read_receipt(stream, path.name)
                if now - receipt["received_at"] < RETENTION_SECONDS:
                    result.append(receipt)
            except (OSError, ValueError):
                bad += 1
        return result, bad, total

    def prune(self):
        """Invoke separately from the web process, including when intake is off."""
        now = int(time.time())
        removed = bad = 0
        with self.locked():
            for path in self.directory.iterdir():
                try:
                    if RECEIPT_ID.fullmatch(path.name):
                        if path.is_symlink() or not path.is_file():
                            raise ValueError("Invalid receipt path")
                        with path.open("rb") as stream:
                            receipt = _read_receipt(stream, path.name)
                        if now - receipt["received_at"] < RETENTION_SECONDS:
                            continue
                    elif not path.name.startswith(".pending-") or now - path.lstat().st_mtime < 3600:
                        continue
                    path.unlink()
                    removed += 1
                except (OSError, ValueError):
                    bad += 1
            if removed:
                self._sync_directory()
        return removed, bad

    def store_logic(self, batch, address, consent):
        # A batch may cross tracks. The receipt is for the whole request.
        # Only keyed fingerprints of the installation and retry ID reach disk.
        body = json.dumps(batch["reports"], sort_keys=True, separators=(",", ":")).encode("ascii")
        marker = dict(track_uuid="0"*32, revision=1, driver="Logic",
                      payload_sha256=self.fingerprint("retry", batch["retry"]))
        return self.store(body, [marker], batch["installation"], address, consent)

    def store(self, body, laps, key, address, consent):
        now = int(time.time())
        uploader = self.fingerprint("key", key)
        month = time.strftime("%Y-%m", time.gmtime(now))
        network = self.fingerprint(f"network:{month}", address)
        previous_month = time.strftime("%Y-%m", time.gmtime(now - 3600))
        addresses = {network, self.fingerprint(f"network:{previous_month}", address)}
        payloads = sorted(lap["payload_sha256"] for lap in laps)
        first = laps[0]
        identity = (first["track_uuid"], first["revision"])
        with self.locked():
            records, bad, total = self.receipts(now)
            if bad:
                raise SpoolUnavailable("A quarantine record needs maintenance")
            related = [record for record in records if (record["track_uuid"], record["revision"]) == identity]
            for record in related:
                if record["uploader"] == uploader and record["payloads"] == payloads:
                    stored = self._checked_body(record)
                    if self.kind == "logic" and stored != body:
                        return "retry_conflict", None
                    self._sync_directory()
                    return "already_queued", record["id"]
            small = self.kind != "lap"
            if (sum(record["network"] in addresses and now - record["received_at"] < 3600 for record in records) >= (120 if small else 12)
                or sum(record["uploader"] == uploader and now - record["received_at"] < 86400 for record in records) >= (100 if small else 4)
                or (self.kind != "logic" and sum(len(record["payloads"]) for record in related if record["uploader"] == uploader)
                    + len(laps) > (100 if small else 14))):
                return "rate_limited", None
            overlapping = [record for record in related if set(payloads).intersection(record["payloads"])]
            if any(record["uploader"] == uploader for record in overlapping):
                return "duplicate_laps", None
            if total >= (1000 if small else MAX_PENDING):
                return "queue_full", None

            receipt = {
                "id": uuid.uuid4().hex, "received_at": now, "consent": consent,
                "track_uuid": identity[0], "revision": identity[1], "driver": first["driver"],
                "payloads": payloads, "body_sha256": hashlib.sha256(body).hexdigest(),
                "uploader": uploader, "network": network,
                "overlap": bool(overlapping),
            }
            with tempfile.NamedTemporaryFile(dir=self.directory, prefix=".pending-", delete=False) as stream:
                pending = Path(stream.name)
                try:
                    stream.write(json.dumps(receipt).encode("ascii") + b"\n")
                    stream.write(body)
                    stream.flush()
                    os.fsync(stream.fileno())
                    os.replace(pending, self.directory / receipt["id"])
                    self._sync_directory()
                finally:
                    pending.unlink(missing_ok=True)
            return "queued", receipt["id"]

    def read(self, identifier):
        if not RECEIPT_ID.fullmatch(identifier):
            return None
        with self.locked():
            records, _, _ = self.receipts(int(time.time()))
            for record in records:
                if record["id"] == identifier:
                    return self._checked_body(record)
            return None
