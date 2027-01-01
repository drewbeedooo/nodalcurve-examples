#!/usr/bin/env bash
set -euo pipefail

# 1. System health & upstream probes
curl -s https://app.nodalcurve.com/health | python3 -m json.tool
curl -s https://app.nodalcurve.com/v1/status/feeds | python3 -m json.tool

# 2. Download 24h x 10-segment ERCOT DAM offer curve (RFC-4180 CSV)
curl -sD - "https://app.nodalcurve.com/v1/bids/dam-curve/export?asset_id=ERCOT_SOLAR_100MW&mode=replay&fmt=csv" -o ercot_offer.csv

# 3. Inspect immutable SHA-256 shadow ledger
curl -s https://app.nodalcurve.com/v1/shadow-ledger | python3 -m json.tool | head -n 40

# 4. List remote MCP tools (Streamable HTTP JSON-RPC 2.0)
curl -s -X POST https://app.nodalcurve.com/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | python3 -m json.tool
