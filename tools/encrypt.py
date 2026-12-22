#!/usr/bin/env python3
"""Encrypt the club stats for the website.

Usage:
    python3 tools/encrypt.py stats.json            # writes data.enc.json next to lock.json

stats.json looks like:
    {
      "updated": "2026-12-21T18:00:00Z",
      "lastWeek": {"start": "2026-12-14", "end": "2026-12-20",
                   "rows": [[rider, miles, rides, longest, elev], ...]},
      "log": [[periodStart, periodEnd, month, rider, miles, rides, longest, elev, note], ...]
    }

Only the PUBLIC key in lock.json is used, so this script never needs the club password.
The page decrypts in the browser after the password unlocks the private key.
"""
import base64, json, os, sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parent.parent
b64 = lambda b: base64.b64encode(b).decode()


def encrypt(stats: dict, lock: dict) -> dict:
    pub = serialization.load_der_public_key(base64.b64decode(lock["publicKey"]))
    key = AESGCM.generate_key(bit_length=256)
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(stats, ensure_ascii=False, separators=(",", ":")).encode(), None)
    ek = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return {"v": 1, "iv": b64(iv), "ek": b64(ek), "ct": b64(ct)}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    stats = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for k in ("updated", "lastWeek", "log"):
        if k not in stats:
            sys.exit(f"stats file is missing '{k}'")
    lock = json.loads((ROOT / "lock.json").read_text())
    out = ROOT / "data.enc.json"
    out.write_text(json.dumps(encrypt(stats, lock)))
    print(f"wrote {out} ({out.stat().st_size:,} bytes) — {len(stats['log'])} log rows, "
          f"{len(stats['lastWeek'].get('rows', []))} riders last week")


if __name__ == "__main__":
    main()
