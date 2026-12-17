"""Exercise the disabled-by-default CTR lap quarantine without a database."""

import json
import math
from pathlib import Path
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ap-web"))

import config
from api.ctr_lap_uploads import AttemptLimit, LOGIC, MEDIA_TYPE, PATH, bp
from ctr_logic_format import decode_logic, summarize
from auth import apply_auth_to_app
from ctr_lap_format import MAX_BODY, InvalidLap, _fnv64
from ctr_lap_spool import LapSpool
from ctr_relic_format import decode_relic


def recording(radius, revision=1, name=b"Test Driver", dirty=False, unsafe=False, version=b"v0.3-test"):
    count = 40
    node_offset, stamps_offset = 160, 160 + 40 * 20
    wire = bytearray(stamps_offset + count * 4 + 8)
    struct.pack_into("<4sHHI", wire, 0, b"NAV2", 3, 128, len(wire))
    wire[16:16 + len(version)] = version
    wire[48:48 + len(name)] = name
    struct.pack_into("<BBBxI", wire, 84, 0, 1, 20, 1)
    wire[96] = 1
    wire[100] = 1
    struct.pack_into("<I", wire, 116, revision)
    struct.pack_into("<IIIIIBBB", wire, 128, count, 400, 400, node_offset, stamps_offset, not dirty, 2, 0)
    for index in range(count):
        angle = 2 * math.pi * index / count
        at = node_offset + index * 20
        struct.pack_into("<hhh", wire, at, round(radius * math.cos(angle)), 0, round(radius * math.sin(angle)))
        struct.pack_into("<HHB", wire, at + 14, 0x4000 if unsafe else 0, 0x7FFF, index // 10)
        struct.pack_into("<I", wire, stamps_offset + index * 4, index * 10)
    struct.pack_into("<Q", wire, len(wire) - 8, _fnv64(wire[:-8]))
    return wire


def envelope(*laps):
    return b"CTL1" + bytes((len(laps), 0, 0, 0)) + b"".join(struct.pack("<I", len(lap)) + lap for lap in laps)


def submission(radius=800, count=3, **kwargs):
    return envelope(*(recording(radius + i * 5, **kwargs) for i in range(count)))


class LapUploadTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.directory = Path(directory)
        self.enterContext(patch.multiple(
            config, CTR_LAP_SPOOL=directory, CTR_LAP_HMAC_KEY="1" * 64,
            CTR_LAP_REVIEWERS=frozenset({"200"}), OWNER_DISCORD_ID="100",
            DISCORD_CLIENT_ID="test", DISCORD_CLIENT_SECRET="test",
        ))
        self.enterContext(patch.dict(config.FEATURES, ctr_lap_uploads=True))
        self.enterContext(patch("api.ctr_lap_uploads.attempt_limit", AttemptLimit()))
        app = Flask("lap-tests", template_folder=str(Path(__file__).resolve().parents[1] / "ap-web" / "templates"))
        app.config.update(TESTING=True, SECRET_KEY="test only")
        apply_auth_to_app(app)
        app.register_blueprint(bp)
        self.client = app.test_client()

    def post(self, body=None, key="a" * 64, consent="1", **kwargs):
        return self.client.post(
            PATH, data=submission() if body is None else body,
            headers={"Authorization": f"Bearer {key}", "X-CTR-Lap-Consent": consent},
            content_type=MEDIA_TYPE, **kwargs,
        )

    def signed_in(self, discord_id):
        with self.client.session_transaction() as session:
            session["user_id"] = 1
        return patch("db.get_user", return_value={"discord_id": discord_id, "is_admin": False})

    def logic_batch(self):
        row = dict(track="country-speedway", revision="b"*64, location=123456,
                   family=2, ordinal=2, logic=0, required=3, boost=1, active=1,
                   speed=1, accel=0, turn=1, racer=3, mode=0, difficulty=1,
                   mask=0, rules=8, seat=-1, reason=0, count=3)
        return dict(schema=1, installation="c"*32, retry="d"*32, reports=[row])

    def logic_post(self, batch, **extra):
        headers = {"Authorization": "Bearer " + "e"*64, "X-CTR-Logic-Consent": "1", **extra}
        return self.client.post(LOGIC, headers=headers, json=batch)

    def enable_logic(self):
        self.enterContext(patch.dict(config.FEATURES, ctr_logic_reports=True, ctr_lap_uploads=False))
        directory = self.directory / "logic-v1"
        directory.mkdir(mode=0o700)
        return directory

    def test_logic_is_separate_and_rejects_bad_envelopes(self):
        batch = self.logic_batch()
        with patch.dict(config.FEATURES, ctr_logic_reports=False):
            self.assertEqual(self.logic_post(batch).status_code, 404)
        self.enable_logic()
        self.assertEqual(self.post().status_code, 404)
        self.assertEqual(self.logic_post(batch, Authorization="").status_code, 401)
        self.assertEqual(self.logic_post(batch, **{"X-CTR-Logic-Consent":"", "X-CTR-Relic-Consent":"1"}).status_code, 400)
        self.assertEqual(self.logic_post(batch, **{"Content-Encoding":"gzip"}).status_code, 415)
        self.assertEqual(self.logic_post(dict(batch, extra="x"*65536)).status_code, 413)
        for change in (dict(name="name"), dict(schema=True), dict(installation=""), dict(retry="xyz"),
                       dict(reports=[]), dict(reports=batch["reports"]*65)):
            self.assertEqual(self.logic_post(dict(batch, **change)).status_code, 422)
        for wire in (b'{"schema":1,"schema":1}', b"["*5000, b"\xff", b"null"):
            with self.assertRaises(InvalidLap):
                decode_logic(wire)

    def test_logic_strict_pickup_fields(self):
        batch = self.logic_batch()
        row = batch["reports"][0]
        for change in (dict(logic=-1), dict(mask=True), dict(family=6), dict(location=0),
                       dict(ordinal=0), dict(count=65536), dict(reason=1), dict(reason=4),
                       dict(track="bad track"), dict(revision="custom"), dict(seed=1234),
                       dict(retry="a"*32), dict(trajectory=[]), dict(speed=1.5)):
            with self.subTest(change=change), self.assertRaises(InvalidLap):
                decode_logic(json.dumps(dict(batch, reports=[dict(row, **change)])).encode())
        batch["reports"] = [dict(row, family=i%5+1, track=f"retail:{i%18}", revision="retail") for i in range(64)]
        self.assertEqual(decode_logic(json.dumps(batch).encode()), batch)

    def test_logic_private_dashboard_and_retry(self):
        directory = self.enable_logic()
        batch = self.logic_batch()
        row = batch["reports"][0]
        batch["reports"].extend([dict(row, logic=1, count=7), dict(row, logic=-1, reason=1, count=1)])
        response = self.logic_post(batch)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.logic_post(batch).json["receipt"], response.json["receipt"])
        self.assertEqual(self.logic_post(dict(batch, reports=[row])).status_code, 409)
        self.assertEqual(self.logic_post(dict(batch, retry="f"*32)).status_code, 201)
        self.assertEqual(self.logic_post(dict(batch, installation="a"*32)).status_code, 201)
        record = (directory / response.json["receipt"]).read_bytes()
        url = LOGIC + "/review"
        self.assertEqual(self.client.get(url).status_code, 401)
        with self.signed_in("300"):
            self.assertEqual(self.client.get(url).status_code, 403)
        with self.signed_in("200"):
            dashboard = self.client.get(url)
            self.assertEqual(dashboard.status_code, 200)
            self.assertEqual(dashboard.headers["Cache-Control"], "no-store")
            for count in (9, 21, 3):
                self.assertIn(f"<strong>{count}</strong> · 2 installation IDs", dashboard.text)
            self.assertIn("country-speedway", dashboard.text)
            self.assertNotIn("country-speedway", self.client.get(url + "?track=other").text)
            for value in (b"127.0.0.1", b"e"*64, b"c"*32, b"d"*32):
                self.assertNotIn(value, record)
                self.assertNotIn(value, dashboard.data)
            for value in ("uploader", "network", "retry", response.json["receipt"]):
                self.assertNotIn(value, dashboard.text)

    def test_logic_filter_by_engine_name_and_id(self):
        self.enable_logic()
        batch = self.logic_batch()
        row = batch["reports"][0]
        batch["reports"] = [dict(row, track=f"retail:{i}", revision="retail", mode=1) for i in range(18)]
        self.assertEqual(self.logic_post(batch).status_code, 201)
        with self.signed_in("100"):
            for query, label in (("crash cove", "Crash Cove (retail:3)"), ("retail:0", "Dingo Canyon (retail:0)")):
                page = self.client.get(LOGIC + "/review", query_string={"track":query})
                self.assertIn(label, page.text)
                self.assertIn("1 location group", page.text)
                self.assertIn("Trophy", page.text)
                self.assertIn("Unavailable", page.text)

    def test_logic_revision_and_location_isolation(self):
        row = self.logic_batch()["reports"][0]
        groups = summarize([("id", [row, dict(row, revision="a"*64), dict(row, seat=3),
                                    dict(row, rules=7), dict(row, location=10), dict(row, family=1)])])
        self.assertEqual(len(groups), 6)

    def test_logic_expiry_and_prune_when_disabled(self):
        from prune_ctr_lap_spool import main
        directory = self.enable_logic()
        response = self.logic_post(self.logic_batch())
        path = directory / response.json["receipt"]
        with patch("time.time", return_value=time.time() + 31*86400):
            with self.signed_in("100"):
                self.assertNotIn("country-speedway", self.client.get(LOGIC + "/review").text)
            with patch.dict(config.FEATURES, ctr_logic_reports=False):
                self.assertEqual(main(), 0)
        self.assertFalse(path.exists())

    def test_relic_consent_review_and_duplicates(self):
        path = "/api/ctr/relic-uploads/v1"
        headers = {"Authorization": "Bearer " + "a"*64, "X-CTR-Relic-Consent": "1"}
        row = dict(schema=1, status="finish", attempt="a"*32, retail=3, cortex=0, lev="", vrm="",
                   laps=3, fill=0, racer=2, ranks=[1, 0, 1, 2], ranks_changed=0, weakened=0,
                   targets=[57600,43200,28800], ticks_per_second=960, driving=59000, frozen=0,
                   unused_freeze=0, penalty=0, clock=59000, broken=0, total=2, missed=2,
                   final=59000, bonus=0, tiers=0, margin=[-1400,-15800,-30200], mode=0, behavior=0,
                   interval_ms=[0]*3, balanced=0, weights=[0]*21, incomplete_hits=0, hits=[])
        post = lambda data: self.client.post(path, headers=headers, json=data)
        self.assertEqual(post(row).status_code, 404)
        (self.directory/"relic-v1").mkdir(mode=0o700)
        with patch.dict(config.FEATURES, ctr_relic_uploads=True, ctr_lap_uploads=False):
            self.assertEqual(self.post().status_code, 404)
            self.assertEqual(self.client.post(path, headers={"Authorization": headers["Authorization"],
                             "X-CTR-Lap-Consent": "1"}, json=row).status_code, 400)
            self.assertEqual(post(dict(row, player="private")).status_code, 422)
            self.assertEqual(post(dict(row, tiers=7)).status_code, 422)
            self.assertEqual(post(dict(row, hits=[[1, -3]])).status_code, 422)
            self.assertEqual(post(row).status_code, 201)
            self.assertEqual(post(row).status_code, 200)
            for k in ("final", "tiers", "margin", "bonus"):
                row.pop(k)
            row.update(status="restart", attempt="c"*32)
            self.assertEqual(post(row).status_code, 201)
            row.update(status="interrupted", attempt="b"*32)
            self.assertEqual(post(row).status_code, 201)
            self.assertEqual(self.client.get(path+"/review").status_code, 401)
            with self.signed_in("300"):
                self.assertEqual(self.client.get(path+"/review").status_code, 403)
            with self.signed_in("200"):
                res = self.client.get(path+"/review")
                self.assertEqual(res.status_code, 200)
                self.assertEqual(len(res.json["records"]), 3)
                for k in (b'"attempt"', b'"uploader"', b'"network"'):
                    self.assertNotIn(k, res.data)

    def test_progressive_finish_clocks(self):
        # Native tools/test-relic-calibration.c schema 2 output, plus the
        # attempt identifier added by the uploader. Rank 3 cancels a penalty.
        row = dict(schema=2, status="finish", attempt="a"*32, retail=3, cortex=0, lev="", vrm="",
                   laps=3, fill=0, racer=0, ranks=[2, 0, 1, 2], ranks_changed=0, weakened=0,
                   targets=[57600, 43200, 28800], ticks_per_second=960, driving=1024, frozen=992,
                   unused_freeze=928, penalty=0, clock=32, broken=2, total=2, missed=0,
                   final=32, bonus=0, tiers=7, margin=[57568, 43168, 28768], mode=2, behavior=0,
                   interval_ms=[0]*3, balanced=0, weights=[0]*21, incomplete_hits=0,
                   hits=[[32, 0, 0, -1, 0], [32, 2, 1, 1, 0]],
                   crate_level=3, crate_max=5, simulated_clock=[1024, 32, 32, 32, 32, 32])

        def decode(**changes):
            return decode_relic(json.dumps({**row, **changes}).encode())

        self.assertEqual(decode(), row)
        with self.assertRaises(InvalidLap):
            decode(simulated_clock=[1024, 64, 64, 64, 32, 32])
        with self.assertRaises(InvalidLap):
            decode(frozen=991)
        with self.assertRaises(InvalidLap):
            decode(simulated_clock=[1024, 32, 32, 32, 32, 0])
        row.update(driving=59000, clock=59000, frozen=0, unused_freeze=0, broken=0, missed=2,
                   final=59000, tiers=0, margin=[-1400, -15800, -30200], hits=[], simulated_clock=[59000]*6)
        self.assertEqual(decode(), row)
        for clocks in ([0]*6, [59000]*5 + [58999]):
            with self.assertRaises(InvalidLap):
                decode(simulated_clock=clocks)
        # A partial hit log cannot reconstruct every simulated rank.
        self.assertEqual(decode(incomplete_hits=1, simulated_clock=[59000]*5 + [58999])["incomplete_hits"], 1)
        for key in ("final", "tiers", "margin", "bonus"):
            del row[key]
        for status in ("interrupted", "restart"):
            self.assertEqual(decode(status=status, clock=58968)["clock"], 58968)

    def test_disabled_feature(self):
        with patch.dict(config.FEATURES, ctr_lap_uploads=False):
            self.assertEqual(self.post().status_code, 404)

    def test_queues_once_and_keeps_credentials_private(self):
        first = self.post()
        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.headers["Cache-Control"], "no-store")
        second = self.post()
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json["receipt"], second.json["receipt"])
        record = self.directory / first.json["receipt"]
        self.assertEqual(record.stat().st_mode & 0o777, 0o600)
        data = record.read_bytes()
        self.assertNotIn(b"a" * 64, data)
        self.assertNotIn(b"127.0.0.1", data)
        alternate = self.post(key="b" * 64)
        self.assertEqual(alternate.status_code, 201)
        self.assertNotEqual(first.json["receipt"], alternate.json["receipt"])
        with self.signed_in("100"):
            self.assertIn(b"possible duplicate", self.client.get(PATH + "/review").data)

    def test_request_headers_and_size_limits(self):
        self.assertEqual(self.post(key="short").status_code, 401)
        self.assertEqual(self.post(consent="old").status_code, 400)
        self.assertEqual(self.post(b"x" * (MAX_BODY + 1)).status_code, 413)
        self.assertEqual(self.client.post(PATH).status_code, 401)
        self.assertEqual(self.post(query_string={"key": "ignored"}).status_code, 415)

    def test_lap_count_bounds(self):
        for count, status in ((0, 422), (1, 201), (2, 201), (7, 201), (8, 422)):
            with self.subTest(count=count):
                self.assertEqual(self.post(submission(radius=800+count*100, count=count)).status_code, status)

    def test_full_width_client_version(self):
        self.assertEqual(self.post(submission(version=b"v" * 32)).status_code, 201)

    def test_attempt_limit_precedes_binary_reader(self):
        with patch("api.ctr_lap_uploads.time.monotonic", return_value=120):
            for _ in range(10):
                self.assertEqual(self.post(b"invalid").status_code, 422)
            with patch("api.ctr_lap_uploads.decode_submission") as decode:
                self.assertEqual(self.post().status_code, 429)
                decode.assert_not_called()

    def test_rejects_invalid_recordings(self):
        lap = recording(800)
        bad_checksum = bytearray(lap)
        bad_checksum[-1] ^= 1
        rows = (
            (submission(dirty=True), "ineligible_lap"),
            (submission(unsafe=True), "unsafe_node"),
            (envelope(lap, recording(805), recording(810, revision=2)), "mixed_recordings"),
            (envelope(lap, lap, recording(810)), "duplicate_laps"),
            (envelope(bad_checksum, recording(805), recording(810)), "bad_checksum"),
            (submission() + b"junk", "bad_envelope"),
        )
        for body, expected in rows:
            with self.subTest(expected=expected):
                response = self.post(body)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json["code"], expected)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_per_key_rate(self):
        for index in range(4):
            self.assertEqual(self.post(submission(900 + 20 * index)).status_code, 201)
        self.assertEqual(self.post(submission(1100, revision=2)).status_code, 429)

    def test_per_address_rate_and_expiration(self):
        initial = int(time.time())
        for index in range(12):
            self.assertEqual(self.post(submission(900 + 20 * index), key=f"{index:064x}").status_code, 201)
        self.assertEqual(self.post(submission(1200)).status_code, 429)
        with patch("ctr_lap_spool.time.time", return_value=initial + 31 * 86400):
            with self.signed_in("100"):
                self.assertIn(b"No laps waiting", self.client.get(PATH + "/review").data)
            self.assertEqual(len([item for item in self.directory.iterdir() if not item.name.startswith(".")]), 12)
            self.assertEqual(LapSpool(config.CTR_LAP_SPOOL, config.CTR_LAP_HMAC_KEY).prune(), (12, 0))
            self.assertEqual(self.post(submission(1200)).status_code, 201)
        self.assertEqual(len([item for item in self.directory.iterdir() if not item.name.startswith(".")]), 1)

    def test_review_access_and_html_escaping(self):
        identifier = self.post(submission(name=b"<script>bad</script>")).json["receipt"]
        review = PATH + "/review"
        self.assertEqual(self.client.get(review).status_code, 401)
        with self.signed_in("300"):
            self.assertEqual(self.client.get(review).status_code, 403)
        with self.signed_in("200"):
            result = self.client.get(review)
            self.assertEqual(result.status_code, 200)
            self.assertIn(b"&lt;script&gt;", result.data)
            self.assertNotIn(b"<script>", result.data)
            result = self.client.get(f"{review}/{identifier}")
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.data.count(b"<polyline"), 3)
            self.assertNotIn(b"<script>", result.data)
            self.assertEqual(self.client.get(f"{review}/.lock").status_code, 404)
        with self.signed_in("100"):
            self.assertEqual(self.client.get(review).status_code, 200)

    def test_refuses_a_nonprivate_spool(self):
        self.directory.chmod(0o755)
        self.assertEqual(self.post().status_code, 503)

    def test_refuses_a_spool_under_public_files(self):
        spool = self.directory / "spool"
        spool.mkdir(mode=0o700)
        with patch("ctr_lap_spool.PUBLIC_FILES", self.directory), patch.object(config, "CTR_LAP_SPOOL", str(spool)):
            self.assertEqual(self.post().status_code, 503)
        self.assertEqual(list(spool.iterdir()), [])

    def test_corrupt_receipt_is_reported_without_hiding_good_records(self):
        self.assertEqual(self.post().status_code, 201)
        record = self.directory / ("a" * 32)
        record.write_text('{"received_at":"bad"}')
        self.assertEqual(self.post(submission(900)).status_code, 503)
        with self.signed_in("100"):
            review = self.client.get(PATH + "/review")
            self.assertIn(b"1 queue records need maintenance", review.data)
            self.assertIn(b"Test Driver", review.data)
        self.assertTrue(record.exists())

    def test_retry_requires_durable_directory(self):
        with patch.object(LapSpool, "_sync_directory", side_effect=OSError):
            self.assertEqual(self.post().status_code, 503)
            self.assertEqual(self.post().status_code, 503)
        retry = self.post()
        self.assertEqual(retry.status_code, 200)
        self.assertTrue((self.directory / retry.json["receipt"]).is_file())

    def test_retry_refuses_a_damaged_receipt_body(self):
        receipt = self.post().json["receipt"]
        record = self.directory / receipt
        record.write_bytes(record.read_bytes()[:-1])
        self.assertEqual(self.post().status_code, 503)
        with self.signed_in("100"):
            self.assertEqual(self.client.get(f"{PATH}/review/{receipt}").status_code, 503)

    def test_corrupt_driver_cannot_break_review_rendering(self):
        healthy = self.post().json["receipt"]
        receipt = self.post(submission(900)).json["receipt"]
        record = self.directory / receipt
        header, body = record.read_bytes().split(b"\n", 1)
        row = json.loads(header)
        row["driver"] = "\ud800"
        record.write_bytes(json.dumps(row).encode("ascii") + b"\n" + body)
        with self.signed_in("100"):
            review = self.client.get(PATH + "/review")
            self.assertEqual(review.status_code, 200)
            self.assertIn(healthy.encode(), review.data)
            self.assertIn(b"1 queue records need maintenance", review.data)


if __name__ == "__main__":
    unittest.main()
