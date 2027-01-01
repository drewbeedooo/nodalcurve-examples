"""Verify HMAC-SHA256 signatures on NodalCurve 09:15 CT / 16:00 CT webhook deliveries."""

from __future__ import annotations

import hashlib
import hmac
import json


def verify_webhook(raw_body: bytes, sig_header: str, secret: str) -> bool:
    """Return True if `X-NodalCurve-Signature` matches HMAC-SHA256 over `raw_body`."""
    expected = "sha256=" + hmac.new(
        secret.encode("utf-8"), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, sig_header.strip())


def main() -> None:
    demo_secret = "whsec_demo_replace_with_your_secret"
    sample_payload = {
        "event": "dam_offer_curves",
        "operating_day": "2027-01-02",
        "iso": "ERCOT",
        "provenance": "LIVE_PRE_CUTOFF",
        "pre_cutoff_compliant": True,
        "sha256_bid_hash": "0" * 64,
        "plants": ["FRYE_SLR_UNIT1", "MAVCRK_W_UNIT1", "SHAMROCK_UNIT1"],
    }
    raw = json.dumps(sample_payload, separators=(",", ":")).encode("utf-8")
    valid_sig = "sha256=" + hmac.new(demo_secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()

    assert verify_webhook(raw, valid_sig, demo_secret) is True
    assert verify_webhook(raw, "sha256=deadbeef", demo_secret) is False
    print("HMAC-SHA256 verification passed (valid accepted, tampered rejected).")


if __name__ == "__main__":
    main()
