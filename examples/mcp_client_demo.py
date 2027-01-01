"""Minimal Streamable HTTP JSON-RPC 2.0 client for NodalCurve's remote MCP server."""

from __future__ import annotations

import json
import urllib.request

MCP_URL = "https://app.nodalcurve.com/mcp"


def rpc(method: str, params: dict | None = None, req_id: int = 1) -> dict:
    body = json.dumps(
        {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
    ).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "nodalcurve-examples/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    tools = rpc("tools/list", req_id=1)["result"]["tools"]
    print(f"Discovered {len(tools)} MCP tools at {MCP_URL}:")
    for t in tools:
        print(f"  - {t['name']}: {t['description'][:72]}...")

    ledger = rpc("tools/call", {"name": "get_shadow_ledger", "arguments": {}}, req_id=2)
    text = ledger["result"]["content"][0]["text"]
    print("\nShadow Ledger Integrity Check:")
    print(text[:500])


if __name__ == "__main__":
    main()
