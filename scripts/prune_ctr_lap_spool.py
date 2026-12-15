"""Prune expired CTR quarantine records using the same lock as intake."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ap-web"))

import config
from ctr_lap_spool import LapSpool


def main():
    try:
        base = LapSpool(config.CTR_LAP_SPOOL, config.CTR_LAP_HMAC_KEY)
        removed, corrupt = base.prune()
        folder = base.directory / "relic-v1"
        if folder.is_symlink():
            raise ValueError("Invalid directory")
        if folder.exists():
            n, bad = LapSpool(folder, base.fingerprint("relic", "v1"), relic=True).prune()
            removed += n
            corrupt += bad
    except (OSError, ValueError):
        print("CTR lap quarantine maintenance unavailable.", file=sys.stderr)
        return 1
    print(f"Removed {removed} expired CTR lap records. {corrupt} records need maintenance.")
    return int(bool(corrupt))


if __name__ == "__main__":
    sys.exit(main())
