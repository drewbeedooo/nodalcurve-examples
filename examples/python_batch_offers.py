"""Call NodalCurve's headless batch DAM offer curve API (up to 50 plants per request).

Zero external dependencies — uses Python standard library only.
Optionally set NODALCURVE_API_KEY="nc_live_..." to use tenant-isolated quotas.
"""

from __future__ import annotations

import json
import os
import urllib.request

API_BASE = os.environ.get("NODALCURVE_API_BASE", "https://app.nodalcurve.com")
API_KEY = os.environ.get("NODALCURVE_API_KEY", "").strip()


def main() -> None:
    payload = {
        "format": "json",
        "qse_code": "EXAMPLE_QSE",
        "items": [
            {"asset_id": "ERCOT_SOLAR_100MW", "mode": "replay", "hour_index": 18},
            {
                "plant": {
                    "display_name": "Stateless West TX Wind 150 MW",
                    "iso": "ERCOT",
                    "fuel_type": "wind",
                    "lat": 31.26,
                    "lon": -99.88,
                    "ac_capacity_mw": 150.0,
                },
                "mode": "replay",
                "hour_index": 18,
            },
        ],
    }
    headers = {"Content-Type": "application/json", "User-Agent": "nodalcurve-examples/1.0"}
    if API_KEY:
        headers["X-API-Key"] = API_KEY

    req = urllib.request.Request(
        f"{API_BASE}/v1/bids/dam-curve/batch",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print(f"HTTP {resp.status} | RateLimit: {resp.headers.get('X-RateLimit-Remaining')}/{resp.headers.get('X-RateLimit-Limit')}")
        print(f"Batch count: {data.get('count', len(data.get('results', [])))}")
        for item in data.get("results", []):
            segs = item.get("segments") or []
            print(
                f"  {item.get('asset_id'):36s} | tau*={item.get('tau_star')} "
                f"| q*={item.get('q_star_mw')} MW | segs={len(segs)} "
                f"| sha256={str(item.get('sha256_offer_hash', ''))[:16]}..."
            )


if __name__ == "__main__":
    main()
