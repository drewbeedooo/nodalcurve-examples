"""Download MIS/SIBR-compacted XML DAM offer curve (strictly increasing MW segments)."""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET


def main() -> None:
    url = "https://app.nodalcurve.com/v1/bids/dam-curve/export?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=xml&compact=true"
    req = urllib.request.Request(url, headers={"User-Agent": "nodalcurve-examples/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_text = resp.read().decode("utf-8")
        sha = resp.headers.get("X-Offer-Package-SHA256", "")
    root = ET.fromstring(xml_text)
    hours = root.findall(".//HourlyOffer")
    print(f"Downloaded {len(hours)} hourly offers | compact={root.attrib.get('compact')} | SHA-256={sha[:16]}...")
    for hr in hours[12:15]:
        pts = [(pt.find("MW").text, pt.find("Price").text) for pt in hr.findall(".//CurvePoint")]
        print(f"  HE {hr.attrib['hourEnding']} ({hr.attrib['activeSegmentCount']} active segs): {pts[:4]}...")


if __name__ == "__main__":
    main()
