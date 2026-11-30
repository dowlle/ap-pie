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


RETENTION_SECONDS = 30 * 86400
MAX_PENDING = 100
RECEIPT_ID = re.compile(r"[0-9a-f]{32}")


class SpoolUnavailable(OSError):
    pass


class LapSpool:
    def __init__(self, directory, secret_hex):
        if not directory or not re.fullmatch(r"[0-9a-f]{64}", secret_hex):
            raise SpoolUnavailable("A private spool and HMAC key are required")
        self.directory = Path(directory)
        self.secret = bytes.fromhex(secret_hex)

    def fingerprint(self, purpose, value):
        return hmac.digest(self.secret, f"{purpose}\0{value}".encode(), "sha256").hex()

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

    def receipts(self, now):
        result = []
        for path in self.directory.iterdir():
            if RECEIPT_ID.fullmatch(path.name):
                with path.open("rb") as stream:
                    receipt = json.loads(stream.readline(8192))
                if now - receipt["received_at"] >= RETENTION_SECONDS:
                    path.unlink()
                else:
                    result.append(receipt)
            elif path.name.startswith(".pending-") and now - path.stat().st_mtime >= 3600:
                path.unlink()
        return result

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
            records = self.receipts(now)
            related = [record for record in records if (record["track_uuid"], record["revision"]) == identity]
            for record in related:
                if record["uploader"] == uploader and record["payloads"] == payloads:
                    return "already_queued", record["id"]
            if (sum(record["network"] in addresses and now - record["received_at"] < 3600 for record in records) >= 12
                or sum(record["uploader"] == uploader and now - record["received_at"] < 86400 for record in records) >= 4
                or sum(len(record["payloads"]) for record in related if record["uploader"] == uploader) + len(laps) > 14):
                return "rate_limited", None
            if any(set(payloads).intersection(record["payloads"]) for record in related):
                return "duplicate_laps", None
            if len(records) >= MAX_PENDING:
                return "queue_full", None

            receipt = {
                "id": uuid.uuid4().hex, "received_at": now, "consent": consent,
                "track_uuid": identity[0], "revision": identity[1], "driver": first["driver"],
                "payloads": payloads, "body_sha256": hashlib.sha256(body).hexdigest(),
                "uploader": uploader, "network": network,
            }
            with tempfile.NamedTemporaryFile(dir=self.directory, prefix=".pending-", delete=False) as stream:
                pending = Path(stream.name)
                try:
                    stream.write(json.dumps(receipt).encode("ascii") + b"\n")
                    stream.write(body)
                    stream.flush()
                    os.fsync(stream.fileno())
                    os.replace(pending, self.directory / receipt["id"])
                    directory_fd = os.open(self.directory, os.O_DIRECTORY)
                    try:
                        os.fsync(directory_fd)
                    finally:
                        os.close(directory_fd)
                finally:
                    pending.unlink(missing_ok=True)
            return "queued", receipt["id"]

    def read(self, identifier, max_body):
        if not RECEIPT_ID.fullmatch(identifier):
            return None
        with self.locked():
            if not any(record["id"] == identifier for record in self.receipts(int(time.time()))):
                return None
            with (self.directory / identifier).open("rb") as stream:
                receipt = json.loads(stream.readline(8192))
                body = stream.read(max_body + 1)
            if hashlib.sha256(body).hexdigest() != receipt["body_sha256"]:
                raise SpoolUnavailable("Quarantine record failed its checksum")
            return body
