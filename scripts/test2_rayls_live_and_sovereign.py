#!/usr/bin/env python3
"""
Test 2: Live Rayls Public Chain Mainnet (72957) + Enygma Public Testnet Pilot (7295799)
        + Open-source raylsnetwork/rayls-sovereign-contracts architectural inspection.
All RPC calls are read-only (no private keys, no transactions sent).
Enygma Public is explicitly labeled as a TESTNET PILOT (test tokens only).
"""
import json, time, urllib.request, os, subprocess, re

MAINNET_RPC = "https://mainnet-rpc.rayls.com"
MAINNET_EXP = "https://explorer.rayls.com/api/v2"
TESTNET_RPC = "https://testnet-rpc.rayls.com"
TESTNET_EXP = "https://testnet-explorer.rayls.com/api/v2"

TOKENONE_VAULT = "0x870c2c4cfAf895f55163385813164E5808AE7029"
ENYGMA_RELAY = "0x57029f958917c80db8cce0ab02d380fe9778b6c3"
USDR_ADDR = "0x0000000000000000000000000000000000000400"

def rpc_call(url, method, params=None):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "User-Agent": "rayls-w8-verifier/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())

def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "rayls-w8-verifier/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())

out = {
    "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "mainnet": {},
    "testnet_enygma_pilot": {},
    "sovereign_contracts_repo": {},
}

# 1) Rayls Public Chain Mainnet (72957)
m_ver = rpc_call(MAINNET_RPC, "web3_clientVersion").get("result")
m_cid = int(rpc_call(MAINNET_RPC, "eth_chainId").get("result"), 16)
m_latest_hex = rpc_call(MAINNET_RPC, "eth_blockNumber").get("result")
m_latest = int(m_latest_hex, 16)
b_latest = rpc_call(MAINNET_RPC, "eth_getBlockByNumber", [hex(m_latest), False]).get("result")
b_prev20 = rpc_call(MAINNET_RPC, "eth_getBlockByNumber", [hex(m_latest - 20), False]).get("result")
t_latest = int(b_latest["timestamp"], 16)
t_prev20 = int(b_prev20["timestamp"], 16)
avg_block_s = round((t_latest - t_prev20) / 20.0, 3)

# Verify TokenOne vault code exists on mainnet
vault_code = rpc_call(MAINNET_RPC, "eth_getCode", [TOKENONE_VAULT, "latest"]).get("result", "0x")
# Verify Besu-style priv_* RPC does not exist on Rayls Public Chain (Reth/Axyl)
priv_probe = rpc_call(MAINNET_RPC, "eea_sendRawTransaction", ["0x"])

out["mainnet"] = {
    "rpc": MAINNET_RPC,
    "client_version": m_ver,
    "chain_id": m_cid,
    "latest_block": m_latest,
    "latest_block_hash": b_latest["hash"],
    "latest_block_timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t_latest)),
    "avg_block_time_20_blocks_sec": avg_block_s,
    "tokenone_vault_address": TOKENONE_VAULT,
    "tokenone_vault_has_bytecode": len(vault_code) > 2,
    "tokenone_vault_bytecode_bytes": (len(vault_code) - 2) // 2,
    "eea_sendRawTransaction_probe": priv_probe.get("error"),
}

# 2) Rayls Testnet (7295799) — Enygma Public Testnet Pilot
t_ver = rpc_call(TESTNET_RPC, "web3_clientVersion").get("result")
t_cid = int(rpc_call(TESTNET_RPC, "eth_chainId").get("result"), 16)
t_latest = int(rpc_call(TESTNET_RPC, "eth_blockNumber").get("result"), 16)
relay_code = rpc_call(TESTNET_RPC, "eth_getCode", [ENYGMA_RELAY, "latest"]).get("result", "0x")

# Fetch recent EnygmaRelay txs from testnet Blockscout API
relay_txs = []
try:
    tx_resp = http_json(f"{TESTNET_EXP}/addresses/{ENYGMA_RELAY}/transactions")
    for tx in tx_resp.get("items", [])[:5]:
        if tx.get("status") == "ok":
            tx_hash = tx["hash"]
            # fetch logs for this tx
            # Follow pagination so every log of the receipt is stored.
            # (The Dec 26 capture kept only logs[:6], which dropped the RLS fee
            # Transfer logs at the end of the shielded relay receipt.)
            logs = []
            logs_url = f"{TESTNET_EXP}/transactions/{tx_hash}/logs"
            while logs_url:
                logs_resp = http_json(logs_url)
                logs.extend(logs_resp.get("items", []))
                nxt = logs_resp.get("next_page_params")
                if nxt:
                    from urllib.parse import urlencode
                    logs_url = f"{TESTNET_EXP}/transactions/{tx_hash}/logs?" + urlencode(nxt)
                else:
                    logs_url = None
            relay_txs.append({
                "hash": tx_hash,
                "block": tx.get("block_number"),
                "timestamp": tx.get("timestamp"),
                "method": tx.get("method"),
                "from": (tx.get("from") or {}).get("hash"),
                "to": (tx.get("to") or {}).get("hash"),
                "log_count": len(logs),
                "event_names": [((l.get("decoded") or {}).get("method_call") or "raw")[:80] for l in logs],
                "logs": [{
                    "index": l.get("index"),
                    "address": (l.get("address") or {}).get("hash"),
                    "contract": (l.get("address") or {}).get("name"),
                    "event": ((l.get("decoded") or {}).get("method_call") or "raw").split("(")[0],
                    "signature": (l.get("decoded") or {}).get("method_call") or "raw",
                    "params": {p.get("name"): p.get("value") for p in ((l.get("decoded") or {}).get("parameters") or [])},
                } for l in logs],
            })
            if len(relay_txs) >= 2:
                break
except Exception as e:
    relay_txs = [{"error": str(e)}]

out["testnet_enygma_pilot"] = {
    "note": "Enygma Public is a TESTNET PILOT on Rayls Testnet (test tokens only, not mainnet).",
    "rpc": TESTNET_RPC,
    "client_version": t_ver,
    "chain_id": t_cid,
    "latest_block": t_latest,
    "enygma_relay_address": ENYGMA_RELAY,
    "enygma_relay_has_bytecode": len(relay_code) > 2,
    "enygma_relay_bytecode_bytes": (len(relay_code) - 2) // 2,
    "sample_shielded_txs": relay_txs,
}

# 3) Open-source raylsnetwork/rayls-sovereign-contracts inspection
repo = "/workspace/rayls-w8-besu-alternatives/repos/rayls-sovereign-contracts"
commit = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
commit_date = subprocess.check_output(["git", "-C", repo, "show", "-s", "--format=%ci", "HEAD"], text=True).strip()

def grep_file(rel_path, pattern):
    p = os.path.join(repo, rel_path)
    if not os.path.exists(p):
        return []
    hits = []
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        for i, line in enumerate(f, 1):
            if re.search(pattern, line):
                hits.append(f"L{i}: {line.strip()}")
    return hits[:12]

enygma_files = []
for root, _, files in os.walk(os.path.join(repo, "src")):
    for fn in sorted(files):
        if "enygma" in fn.lower() or "participant" in fn.lower() or "accessmanager" in fn.lower():
            enygma_files.append(os.path.relpath(os.path.join(root, fn), repo))

out["sovereign_contracts_repo"] = {
    "repo_url": "https://github.com/raylsnetwork/rayls-sovereign-contracts",
    "head_commit": commit,
    "head_commit_date": commit_date,
    "license": "Apache-2.0",
    "key_privacy_and_governance_files": enygma_files,
    "participant_storage_auditor_and_viewkey_lines": grep_file(
        "src/privateHub/ParticipantStorage/ParticipantStorageV1.sol",
        r"(Role|AUDITOR|viewKey|operator|chainId|Status|FROZEN)"
    ),
    "access_manager_lines": grep_file(
        "src/privateHub/AccessControl/RaylsAccessManagerV1.sol",
        r"(contract |function |ROLE|AUDITOR|OPERATOR)"
    ),
}

out_path = "/workspace/rayls-w8-besu-alternatives/evidence/test2_rayls_live_and_sovereign.json"
with open(out_path, "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
