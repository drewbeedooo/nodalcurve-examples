"""Download MIS/SIBR-compacted XML DAM offer curves and verify SHA-256 header parity.

Demonstrates all three XML profiles: `staging`, `ercot_mis`, and `caiso_sibr`.
"""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET


def fetch_and_verify(url: str, label: str) -> ET.Element:
    req = urllib.request.Request(url, headers={"User-Agent": "nodalcurve-examples/1.2"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_text = resp.read().decode("utf-8")
        sha_hdr = resp.headers.get("X-Offer-Package-SHA256", "")
    root = ET.fromstring(xml_text)

    # Strip optional XML namespace (used by `ercot_mis`) for uniform tag lookup.
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag.split("}", 1)[0] + "}"
    xml_sha = (root.findtext(f"./{ns}Metadata/{ns}OfferHashSHA256") or "").strip()
    assert sha_hdr and xml_sha, f"[{label}] Missing SHA-256 header or XML <OfferHashSHA256>"
    assert sha_hdr == xml_sha, f"[{label}] SHA-256 mismatch: header={sha_hdr} vs xml={xml_sha}"

    print(
        f"[{label}] root={root.tag.replace(ns, '')} profile={root.attrib.get('profile', 'staging')} "
        f"compact={root.attrib.get('compact')} | SHA-256 verified: {sha_hdr[:16]}..."
    )
    return root


def main() -> None:
    base = "https://app.nodalcurve.com/v1/bids/dam-curve/export"
    # 1. Staging compact XML
    r_stg = fetch_and_verify(f"{base}?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=xml&compact=true", "staging")
    hours = r_stg.findall(".//HourlyOffer")
    for hr in hours[12:14]:
        pts = [(pt.findtext("MW"), pt.findtext("Price")) for pt in hr.findall(".//CurvePoint")]
        print(f"  HE {hr.attrib['hourEnding']} ({hr.attrib['activeSegmentCount']} active segs): {pts[:4]}...")

    # 2. Native ERCOT MIS profile
    r_mis = fetch_and_verify(
        f"{base}?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=xml&profile=ercot_mis&hsl_mw=100&lsl_mw=0&ramp_rate_mw_min=5",
        "ercot_mis",
    )
    ns_e = r_mis.tag.split("}", 1)[0] + "}" if r_mis.tag.startswith("{") else ""
    print(f"  ERCOT MIS HourlyOffer count={len(r_mis.findall(f'.//{ns_e}HourlyOffer'))}")

    # 3. Native CAISO SIBR profile
    r_sibr = fetch_and_verify(
        f"{base}?asset_id=CAISO_SOLAR_100MW&mode=replay&fmt=xml&profile=caiso_sibr&sc_id=DEMO_SC&hsl_mw=100&lsl_mw=0",
        "caiso_sibr",
    )
    print(f"  CAISO SIBR HourlyEnergyBid count={len(r_sibr.findall('.//HourlyEnergyBid'))}")


if __name__ == "__main__":
    main()
