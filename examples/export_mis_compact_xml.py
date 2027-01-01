"""Download MIS/SIBR-compacted and full XML DAM offer curves + EWS/SOAP envelopes.

Demonstrates `staging`, `ercot_mis` (optional `envelope=ews`), and `caiso_sibr`
(optional `envelope=sibr_soap`), honoring `compact=true|false` and custom `resource_id`,
and strictly asserts `X-Offer-Package-SHA256 == <OfferHashSHA256>` on every response.
"""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET


def _find_offer_hash(root: ET.Element) -> str:
    for elem in root.iter():
        local = elem.tag.split("}", 1)[-1]
        if local == "OfferHashSHA256" and elem.text:
            return elem.text.strip()
    return ""


def fetch_and_verify(url: str, label: str) -> ET.Element:
    req = urllib.request.Request(url, headers={"User-Agent": "nodalcurve-examples/1.3"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_text = resp.read().decode("utf-8")
        sha_hdr = resp.headers.get("X-Offer-Package-SHA256", "")
    root = ET.fromstring(xml_text)
    xml_sha = _find_offer_hash(root)
    assert sha_hdr and xml_sha, f"[{label}] Missing SHA-256 header or XML <OfferHashSHA256>"
    assert sha_hdr == xml_sha, f"[{label}] SHA-256 mismatch: header={sha_hdr} vs xml={xml_sha}"

    local_root = root.tag.split("}", 1)[-1]
    print(f"[{label}] root={local_root} | SHA-256 verified: {sha_hdr[:16]}...")
    return root


def main() -> None:
    base = "https://app.nodalcurve.com/v1/bids/dam-curve/export"

    # 1. Staging compact XML
    r_stg = fetch_and_verify(f"{base}?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=xml&compact=true", "staging-compact")
    print(f"  HourlyOffer count={len(r_stg.findall('.//HourlyOffer'))}")

    # 2. Native ERCOT MIS EWS envelope (compact=true + custom resource_id)
    r_ews = fetch_and_verify(
        f"{base}?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=xml&profile=ercot_mis&resource_id=FRYE_SLR_UNIT1&envelope=ews&hsl_mw=100&lsl_mw=0&ramp_rate_mw_min=5&compact=true",
        "ercot_mis-ews-compact",
    )
    print(f"  EWS envelope attr={r_ews.attrib.get('envelope')}")

    # 3. Native CAISO SIBR SOAP envelope (compact=false emits all 10 segments!)
    r_soap = fetch_and_verify(
        f"{base}?asset_id=CAISO_SOLAR_100MW&mode=replay&fmt=xml&profile=caiso_sibr&sc_id=DEMO_SC&resource_id=SP15_PV_UNIT1&envelope=sibr_soap&hsl_mw=100&lsl_mw=0&compact=false",
        "caiso_sibr-soap-full10",
    )
    seg_counts = {el.attrib.get("activeSegmentCount") for el in r_soap.iter() if el.tag.endswith("HourlyEnergyBid")}
    print(f"  SOAP envelope attr={r_soap.attrib.get('envelope')} | activeSegmentCount set={seg_counts}")


if __name__ == "__main__":
    main()
