#!/usr/bin/env python3
"""
One-command verifier for:
"What are the alternatives to Hyperledger Besu for banks?" (Dec 26, 2026)

Verifies SHA-256 hashes of all 13 committed scripts and raw evidence files,
and asserts every metric, RPC error, live runtime execution, and privacy check
across all 5 hands-on live runtime proofs cited in the Deep Answer.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(ROOT, "evidence")
SHA_FILE = os.path.join(ROOT, "SHA256SUMS.txt")

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
PURPLE = "\033[95m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

passed = 0
failed = 0

def check(cond: bool, label: str, detail: str = ""):
    global passed, failed
    if cond:
        passed += 1
        extra = f" {DIM}({detail}){RESET}" if detail else ""
        print(f"{GREEN}PASS{RESET}  {label}{extra}")
    else:
        failed += 1
        extra = f" ({detail})" if detail else ""
        print(f"{RED}FAIL{RESET}  {label}{extra}")

def section(title: str):
    print(f"\n{BOLD}{PURPLE}{title}{RESET}")

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

print(f"{BOLD}{YELLOW}Rayls Rail Deep Answer Verifier{RESET} {DIM}| Hyperledger Besu Alternatives for Banks (Dec 26, 2026){RESET}")
print(f"{DIM}Read-only offline check over 5 live runtime proofs + 13-file SHA-256 manifest{RESET}")

# 0. SHA-256 Manifest
section("[0/5] SHA-256 Evidence Manifest")
with open(SHA_FILE) as f:
    sha_lines = [l.strip() for l in f if l.strip()]
check(len(sha_lines) == 13, "manifest.count", f"{len(sha_lines)} hashed scripts & evidence files")
for line in sha_lines:
    expected, rel = line.split(None, 1)
    rel = rel.strip()
    fpath = os.path.join(ROOT, rel)
    exists = os.path.isfile(fpath)
    actual = sha256_file(fpath) if exists else "MISSING"
    check(exists and actual == expected, f"sha256.{os.path.basename(rel)}", f"{actual[:12]}...")

# Load JSONs
with open(os.path.join(EV, "test1_besu_plain_qbft.json")) as f:
    t1 = json.load(f)
with open(os.path.join(EV, "test2_rayls_live_and_sovereign.json")) as f:
    t2 = json.load(f)
with open(os.path.join(EV, "test3_prividium_core_gate.json")) as f:
    t3 = json.load(f)
with open(os.path.join(EV, "test4_canton_subtx_privacy.json")) as f:
    t4 = json.load(f)
with open(os.path.join(EV, "test5_rayls_private_network.json")) as f:
    t5 = json.load(f)

# 1. Plain Hyperledger Besu 26.11.3
section("[1/5] Plain Hyperledger Besu 26.11.3 (Local QBFT)")
check("v26.11.3" in t1["client_version"], "besu.client_version", t1["client_version"])
check(len(t1["qbft_validators"]) == 1, "besu.qbft_validator_active", t1["qbft_validators"][0][:14] + "...")
eea = t1["removed_tessera_privacy_rpcs"]["eea_sendRawTransaction"]
priv = t1["removed_tessera_privacy_rpcs"]["priv_getPrivacyPrecompileAddress"]
check(eea["code"] == -32601, "besu.eea_sendRawTransaction_removed", f"JSON-RPC {eea['code']} {eea['message']}")
check(priv["code"] == -32601, "besu.priv_getPrivacyPrecompile_removed", f"JSON-RPC {priv['code']} {priv['message']}")
check(t1["contract"]["name"] == "BankUSD" and t1["contract"]["deploy_block"] == 2,
      "besu.BankUSD_deployed", f"{t1['contract']['address'][:14]}... block {t1['contract']['deploy_block']}")
st = t1["settlement_bankA_to_bankB"]
check(st["amount_bUSD"] == 1000000 and st["status"] == 1 and st["block_number"] == 10,
      "besu.bankA_to_bankB_settled", f"1,000,000 bUSD block {st['block_number']} gas {st['gas_used']}")
cr = t1["competitorC_read_test"]
check(cr["can_read_transfer_event_plaintext"] is True, "besu.competitorC_reads_plaintext_event", "Transfer decoded in full")
check(cr["can_read_bankA_balance"] == 4000000 and cr["can_read_bankB_balance"] == 1000000,
      "besu.competitorC_reads_balances", "BankA=4,000,000 bUSD, BankB=1,000,000 bUSD")
check(cr["can_read_raw_calldata_prefix"].startswith("0xa9059cbb"),
      "besu.competitorC_reads_raw_calldata", cr["can_read_raw_calldata_prefix"][:22] + "...")

# 2. Rayls Live Mainnet + Enygma Public Testnet Pilot + Sovereign Contracts
section("[2/5] Rayls Mainnet (72957) + Enygma Public Testnet Pilot (7295799) + Sovereign")
mn = t2["mainnet"]
check(mn["chain_id"] == 72957 and mn["latest_block"] == 17232372,
      "rayls.mainnet_live", f"chain {mn['chain_id']} block {mn['latest_block']:,} client {mn['client_version'].split()[0]}")
check(mn["avg_block_time_20_blocks_sec"] == 1.3,
      "rayls.mainnet_cadence", f"{mn['avg_block_time_20_blocks_sec']} s avg over 20 blocks")
check(mn["tokenone_vault_has_bytecode"] and mn["tokenone_vault_bytecode_bytes"] == 11565,
      "rayls.tokenone_vault_bytecode", f"{mn['tokenone_vault_bytecode_bytes']:,} bytes at {mn['tokenone_vault_address'][:12]}...")
ep = t2["testnet_enygma_pilot"]
check(ep["chain_id"] == 7295799 and ep["enygma_relay_has_bytecode"] and ep["enygma_relay_bytecode_bytes"] == 7926,
      "rayls.enygma_public_testnet_pilot", f"chain {ep['chain_id']} relay {ep['enygma_relay_bytecode_bytes']:,} bytes (testnet pilot)")
relay_tx = [tx for tx in ep["sample_shielded_txs"] if tx["method"] == "relay"][0]
logs = relay_tx.get("logs", [])
events = [l["event"] for l in logs]
check(relay_tx["block"] == 30237439 and relay_tx["log_count"] == 14 and len(logs) == 14,
      "rayls.enygma_shielded_relay_tx", f"{relay_tx['hash'][:14]}... block {relay_tx['block']:,} ({relay_tx['log_count']} logs, all {len(logs)} stored)")

# The payment is shielded: Nullifier, Commitment and EncryptedNote events are present,
# and no log carries a plaintext payment sender, receiver or amount.
# The only plaintext ERC-20 Transfer logs are the RLS gas fee payout:
#   154.56 RLS shared vault -> relay, then the relay splits it into 20.16 (treasury) and 134.4 (relayer).
SHARED_VAULT = "0x9c5ad5e5ea5b5910e7fd1e1cc7b70ce0e4bf06c2"
RELAY = "0x57029f958917c80db8cce0ab02d380fe9778b6c3"
RLS = "0x07e17e17e17e17e17e17e17e17e17e17e17e17ea"
TREASURY = "0x71af09966cbed4434cca97c40fa38b8083548b95"
RELAYER = (relay_tx.get("from") or "").lower()
E18 = 10 ** 18

def low(x):
    return (x or "").lower()

shielded = all(e in events for e in ("Nullifier", "Commitment", "EncryptedNote"))
transfers = [l for l in logs if l["event"] == "Transfer"]
fee_payout = [
    (SHARED_VAULT, RELAY, 15456 * E18 // 100),
    (RELAY, TREASURY, 2016 * E18 // 100),
    (RELAY, RELAYER, 1344 * E18 // 10),
]
got = [(low(l["params"].get("from")), low(l["params"].get("to")), int(l["params"].get("value", -1))) for l in transfers]
fee_token_ok = all(low(l["address"]) == RLS for l in transfers) and relay_tx.get("fee_token", {}).get("symbol") == "RLS"
paid = [l for l in logs if l["event"] == "FeePaidOut"]
settled = [l for l in logs if l["event"] == "FeeSettled"]
fee_events_ok = (
    len(paid) == 1 and len(settled) == 1
    and low(paid[0]["params"].get("token")) == RLS and low(paid[0]["params"].get("to")) == RELAY
    and int(paid[0]["params"].get("amount", -1)) == 15456 * E18 // 100
    and low(settled[0]["params"].get("token")) == RLS
    and int(settled[0]["params"].get("amount", -1)) == 15456 * E18 // 100
    and int(settled[0]["params"].get("relayerPart", -1)) == 1344 * E18 // 10
    and int(settled[0]["params"].get("treasuryPart", -1)) == 2016 * E18 // 100
)
# Every log is either a shielded-payment event, the price event, or part of the fee payout.
known = {"PriceUsed", "Nullifier", "Commitment", "EncryptedNote", "FeePaidOut", "Transfer", "FeeSettled"}
only_fee_transfers = len(transfers) == 3 and got == fee_payout and fee_token_ok and fee_events_ok and set(events) <= known
check(shielded and only_fee_transfers,
      "rayls.enygma_payment_shielded_fee_only",
      "payment shielded; only Transfers are RLS gas fee")
sv = t2["sovereign_contracts_repo"]
check(sv["head_commit"].startswith("ed886388") and sv["license"] == "Apache-2.0",
      "rayls.sovereign_contracts_apache2", f"commit {sv['head_commit'][:8]} ({sv['license']})")
files_joined = " ".join(sv["key_privacy_and_governance_files"])
check("ParticipantStorageV1.sol" in files_joined and "EnygmaManagerV1.sol" in files_joined and "RaylsAccessManagerV1.sol" in files_joined,
      "rayls.sovereign_governance_modules", "ParticipantStorageV1 + EnygmaManagerV1 + RaylsAccessManagerV1")

# 3. ZKsync Prividium Core (Live Runtime Execution)
section("[3/5] ZKsync Prividium Core (Live Permix RPC Gate Execution)")
check(t3["head_commit"].startswith("4f1347d8"), "prividium.repo_commit", f"commit {t3['head_commit'][:8]}")
check("Apache-2.0" in t3["license"] and "not the full commercial offering" in t3["readme_boundary_excerpt"],
      "prividium.license_boundary", "Apache-2.0 proxy/API; commercial admin/user UI & ops excluded")
gated = [g["method"] for g in t3["gated_read_rpc_permissions"]]
expected_gated = [
    "eth_getBlockByNumber",
    "eth_getLogs",
    "eth_getTransactionByHash",
    "eth_getTransactionReceipt",
]
check(gated == expected_gated, "prividium.four_gated_read_rpcs", ", ".join(gated))
rt = t3["live_runtime_execution"]
vt = rt["official_vitest_suite"]
check(vt["tests_passed"] == 65 and vt["tests_failed"] == 0,
      "prividium.vitest_suite_live", f"{vt['tests_passed']}/65 passed ({vt['test_files_passed']} files)")
px = rt["live_http_jsonrpc_proxy_test"]
check(px["authorized_bank_allowed_count"] == 4,
      "prividium.authorized_zone_bank_allowed", "4/4 gated read RPCs returned HTTP 200")
check(px["competitor_c_org_scoped_blocked_count"] == 4,
      "prividium.org_scoped_competitor_blocked", "4/4 blocked HTTP 403 / JSON-RPC -32001")
check(px["competitor_c_unauthorized_blocked_count"] == 4,
      "prividium.unauthorized_competitor_blocked", "4/4 blocked HTTP 403 / JSON-RPC -32001")
check(px["unlisted_method_negative_control"]["allowed"] is False and px["unlisted_method_negative_control"]["http_status"] == 403,
      "prividium.unlisted_method_denied", "eth_chainId denied HTTP 403 (-32001)")

# 4. Canton 3.8.1 Local 3-Bank BFT
section("[4/5] Canton 3.8.1 (Local 3-Bank BFT Sub-Transaction Privacy)")
check(t4["contracts_created"] == 10 and len(t4["contract_ids"]) == 10,
      "canton.bilateral_ious_created", "10/10 BankA->BankB USD IOUs settled")
check(t4["bankA_party_acs_iou_count"] == 10 and t4["bankB_party_acs_iou_count"] == 10,
      "canton.counterparties_see_all", "BankA=10/10, BankB=10/10")
check(t4["competitorC_party_acs_count"] == 0 and t4["competitorC_node_operator_acs_all_count"] == 0,
      "canton.competitorC_sees_zero_private", "party ACS=0, node operator ACS=0")
check(t4["competitorC_sees_any_created_contract_id"] is False,
      "canton.competitorC_no_contract_id_leak", "0/10 created IDs visible")
check(t4["competitorC_sees_control_contract"] is True and t4["competitorC_still_sees_none_of_private"] is True,
      "canton.positive_control_verified", "CompetitorC sees 1/1 own control IOU, still 0/10 private")
lat = t4["latency_submit_to_commit"]
vis = t4["latency_submit_to_visible_at_bankB"]
check(lat["median_ms"] == 944.1 and vis["median_ms"] == 959.3,
      "canton.bft_settlement_latency", f"commit median {lat['median_ms']} ms, BankB visible {vis['median_ms']} ms")

# 5. Live Rayls Private Network 3-Bank Besu-Replacement Proof
section("[5/5] Rayls Private Network (Live 3-Bank Besu-Replacement Stack)")
check(t5["chain_ids"] == {"A": 12345, "B": 12346, "C": 12347, "PNH": 1337},
      "rayls_pn.three_bank_topology", "BankA=12345, BankB=12346, CompetitorC=12347, PNH=1337")
s5 = t5["settlement_bankA_to_bankB"]
check(s5["amount_BUSD"] == 1000000 and s5["status"] == 1 and s5["bankB_balance_after"] == 1000000 and s5["supply_conserved"] is True,
      "rayls_pn.bankA_to_bankB_settled", f"1,000,000 BUSD mirrored at {s5['bankB_mirror_token'][:12]}..., supply conserved 5,000,000")
c5 = t5["competitorC_spy_test"]
check(c5["detected_anything"] is False and len(c5["raw_block_scan_hits"]) == 0,
      "rayls_pn.competitorC_sees_zero", f"0 hits across {c5['txs_scanned']} txs on chain {c5['chain_id']}")
pnh5 = t5["private_network_hub_window"]
check(pnh5["plaintext_addr_hits"] == 0 and pnh5["plaintext_amount_word_hits"] == 0,
      "rayls_pn.pnh_zero_plaintext", f"0 addr & 0 amount hits across {pnh5['tx_count']} hub txs")
aud5 = t5["auditor_governance_api"]
check(aud5["participants_count"] == 4 and aud5["transaction_records_total"] >= 2,
      "rayls_pn.auditor_api_indexed", f"{aud5['participants_count']} participants, {aud5['transaction_records_total']} cross-bank txs indexed")
pc5 = t5["positive_control_bankA_to_competitorC"]
check(pc5["competitorC_balance_after"] == 25000 and pc5["competitorC_still_sees_zero_bankB"] is True and pc5["total_supply_conserved_across_A_B_C"] is True,
      "rayls_pn.positive_control_and_conservation", "C received 25,000 BUSD, still 0 BankB data, A+B+C=5,000,000")

total = passed + failed
print(f"\n{BOLD}{YELLOW}RESULT: {passed}/{total} PASS{RESET} {DIM}({failed} failed){RESET}")
sys.exit(0 if failed == 0 else 1)
