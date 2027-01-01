"""Verify HMAC-SHA256 signatures (V2 replay-protected & V1 legacy) on NodalCurve webhooks."""

from __future__ import annotations

import hashlib
import hmac
import json
import time


def verify_webhook_v2(raw_body: bytes, sig_v2: str, secret: str, max_age_s: int = 300) -> bool:
    """Recommended: verify `X-NodalCurve-Signature-V2: t=<epoch>,v1=<hex>` with replay guard."""
    parts = dict(p.split("=", 1) for p in sig_v2.split(",") if "=" in p)
    ts, v1 = parts.get("t", ""), parts.get("v1", "")
    if not ts.isdigit() or abs(int(time.time()) - int(ts)) > max_age_s:
        return False
    msg = f"{ts}.".encode("utf-8") + raw_body
    expected = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, v1)


def verify_webhook_v1(raw_body: bytes, sig_header: str, secret: str) -> bool:
    """Backward-compatible: verify `X-NodalCurve-Signature: sha256=<hex>` over raw body."""
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig_header.strip())


def main() -> None:
    secret = "whsec_demo_replace_with_your_secret"
    ts = str(int(time.time()))
    sample_payload = {
        "event_type": "dam_offer_curves",
        "operating_day": "2027-01-03",
        "iso": "ERCOT",
        "provenance": "LIVE_PRE_CUTOFF",
        "decision_cutoff_utc": "2027-01-02T15:30:00+00:00",
        "sha256_bid_hash": "0" * 64,
        "plants": [
            {
                "plant_id": "FRYE_SLR_UNIT1",
                "resource_node": "FRYE_SLR_ALL",
                "mean_tau_star": 0.62,
                "mean_q_star_mw": 41.2,
                "sha256_offer_hash": "0" * 64,
            }
        ],
        "attribution": "Derived risk analytics incorporating modified ECMWF, NOAA, and experimental Google DeepMind WeatherNext data; not an official weather warning; never use for life-safety decisions",
    }
    raw = json.dumps(sample_payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    v2_hex = hmac.new(secret.encode("utf-8"), f"{ts}.".encode("utf-8") + raw, hashlib.sha256).hexdigest()
    v2_hdr = f"t={ts},v1={v2_hex}"
    v1_hdr = "sha256=" + hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()

    assert verify_webhook_v2(raw, v2_hdr, secret) is True
    assert verify_webhook_v2(raw, "t=1000000,v1=" + v2_hex, secret) is False
    assert verify_webhook_v1(raw, v1_hdr, secret) is True
    assert verify_webhook_v1(raw, "sha256=deadbeef", secret) is False
    print("HMAC-SHA256 V2 (replay-protected) + V1 (legacy) verification passed.")


if __name__ == "__main__":
    main()
