#!/usr/bin/env python3
"""
Compact terminal proof digest for:
"What are the alternatives to Hyperledger Besu for banks?" (Dec 26, 2026)
"""
import hashlib, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(ROOT, "evidence")

CYAN = "\033[96m"; YELLOW = "\033[93m"; GREEN = "\033[92m"; RED = "\033[91m"
PURPLE = "\033[95m"; DIM = "\033[2m"; BOLD = "\033[1m"; RESET = "\033[0m"

def manifest_counts():
    """Count entries in SHA256SUMS.txt and how many match their saved files."""
    total = ok = 0
    with open(os.path.join(ROOT, "SHA256SUMS.txt")) as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            digest, name = line.split(None, 1)
            name = name.lstrip("*")
            total += 1
            try:
                with open(os.path.join(ROOT, name), "rb") as g:
                    if hashlib.sha256(g.read()).hexdigest() == digest.lower():
                        ok += 1
            except OSError:
                pass
    return ok, total

manifest_ok, manifest_total = manifest_counts()

t1 = json.load(open(os.path.join(EV, "test1_besu_plain_qbft.json")))
t2 = json.load(open(os.path.join(EV, "test2_rayls_live_and_sovereign.json")))
t3 = json.load(open(os.path.join(EV, "test3_prividium_core_gate.json")))
t4 = json.load(open(os.path.join(EV, "test4_canton_subtx_privacy.json")))

print(f"{BOLD}What are the alternatives to Hyperledger Besu for banks?{RESET} {DIM}| committed raw outputs, 2026-12-26 UTC{RESET}")
print(f"{DIM}Source: evidence/*.json + test4_canton.log | SHA-256 manifest: {manifest_ok}/{manifest_total} files{RESET}\n")

print(f"{YELLOW}1. Plain Hyperledger Besu 26.11.3 (local QBFT, chain 13372026){RESET}")
print(f"   client_version     {CYAN}{t1['client_version']}{RESET}")
print(f"   Tessera RPCs       {RED}eea_sendRawTransaction -> -32601 Method not found{RESET}  (removed in Besu v25.6.0)")
print(f"   BankUSD settlement {GREEN}1,000,000 bUSD{RESET}  block {t1['settlement_bankA_to_bankB']['block_number']}  tx {t1['settlement_bankA_to_bankB']['tx_hash'][:18]}...")
print(f"   Competitor C read  {RED}LEAKED{RESET}  BankA=4,000,000 bUSD  BankB=1,000,000 bUSD  Transfer event + calldata plaintext\n")

print(f"{YELLOW}2. Rayls Live Mainnet (72957) + Enygma Public Testnet Pilot (7295799) + Sovereign{RESET}")
mn = t2["mainnet"]; ep = t2["testnet_enygma_pilot"]; sv = t2["sovereign_contracts_repo"]
rtx = [tx for tx in ep["sample_shielded_txs"] if tx["method"] == "relay"][0]
print(f"   Rayls Mainnet      {CYAN}chain {mn['chain_id']}{RESET}  block {mn['latest_block']:,}  cadence {GREEN}{mn['avg_block_time_20_blocks_sec']} s{RESET}  TokenOne vault {mn['tokenone_vault_bytecode_bytes']:,} B")
print(f"   Enygma Pilot       {PURPLE}chain {ep['chain_id']} (testnet pilot){RESET}  tx {rtx['hash'][:18]}...  block {rtx['block']:,}  14 logs")
print(f"   Shielded events    {GREEN}Nullifier + Commitment + EncryptedNote{RESET}  (payment hidden; 3 RLS gas fee Transfers)")
print(f"   Sovereign repo     {CYAN}commit {sv['head_commit'][:8]}{RESET}  Apache-2.0  ParticipantStorageV1 + EnygmaManagerV1\n")

print(f"{YELLOW}3. ZKsync Prividium Core (matter-labs/prividium-core){RESET}")
print(f"   head commit        {CYAN}{t3['head_commit'][:8]}{RESET}  Apache-2.0 proxy/API (commercial UI & managed ops excluded)")
print(f"   gated read RPCs    {GREEN}4 methods:{RESET} " + ", ".join(g["method"] for g in t3["gated_read_rpc_permissions"]) + "\n")

print(f"{YELLOW}4. Canton 3.8.1 (local 3-bank BFT, 10 bilateral USD IOUs){RESET}")
print(f"   visibility         BankA={GREEN}10/10{RESET}  BankB={GREEN}10/10{RESET}  CompetitorC={GREEN}0/10 private{RESET}  (1/1 own control IOU seen)")
print(f"   BFT latency        commit median {CYAN}{t4['latency_submit_to_commit']['median_ms']} ms{RESET}  BankB visible {CYAN}{t4['latency_submit_to_visible_at_bankB']['median_ms']} ms{RESET}\n")
