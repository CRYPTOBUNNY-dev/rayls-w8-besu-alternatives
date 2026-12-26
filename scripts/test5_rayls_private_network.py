#!/usr/bin/env python3
"""
Test 5: Live Rayls Private Network 3-Bank Besu-Replacement Proof
Runs against the official local 3-participant Rayls Private Network stack:
  rayls init --full --members 3 --public-chain local --no-blockscout

Participants:
  - Bank A       (chain 12345, http://127.0.0.1:8545)
  - Bank B       (chain 12346, http://127.0.0.1:8546)
  - Competitor C (chain 12347, http://127.0.0.1:8547)
  - Private Network Hub / Commit Chain (chain 1337, http://127.0.0.1:3445)
  - Auditor / Governance API (http://127.0.0.1:9100)

Verifies:
  1. Bank A deploys ERC-20 BUSD (5,000,000 supply) and settles 1,000,000 BUSD privately to Bank B.
  2. Bank A + Bank B see exact balances (4,000,000 free on A + 1,000,000 mirrored on B = 5,000,000 conserved).
  3. Competitor C sees 0 private transfers, 0 Bank B address hits, 0 leaked balances on its own Sovereign RPC.
  4. Private Network Hub carries 0 plaintext Bank B address hits and 0 plaintext 1,000,000 amount words in the window.
  5. Auditor / Governance API sees the private settlement, Bank A & Bank B balances, and total supply (shielded from competitors, visible to the auditor).
  6. Positive control: Bank A -> Competitor C (25,000 BUSD) IS detected by Competitor C's ledger while Bank B's settlement remains invisible.
"""
import argparse, datetime, hashlib, json, sys, time, urllib.request
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account import Account

ap = argparse.ArgumentParser()
ap.add_argument("--token-a", required=True)
ap.add_argument("--resource-id", required=True)
ap.add_argument("--endpoint", default="0x4A679253410272dd5232B3Ff7cF5dbB88f295319")
ap.add_argument("--private-key", required=True)
ap.add_argument("--out", default="/tmp/rayls-w8/test5_rayls_private_network.json")
args = ap.parse_args()

RPC = {
    "A": "http://127.0.0.1:8545",
    "B": "http://127.0.0.1:8546",
    "C": "http://127.0.0.1:8547",
    "PNH": "http://127.0.0.1:3445",
}
CHAIN = {"A": 12345, "B": 12346, "C": 12347}
GOV = "http://127.0.0.1:9100"

w3 = {k: Web3(Web3.HTTPProvider(v, request_kwargs={"timeout": 30})) for k, v in RPC.items()}
for _w in w3.values():
    _w.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

ERC20_ABI = [
    {"name": "balanceOf", "type": "function", "stateMutability": "view", "inputs": [{"name": "a", "type": "address"}], "outputs": [{"type": "uint256"}]},
    {"name": "totalSupply", "type": "function", "stateMutability": "view", "inputs": [], "outputs": [{"type": "uint256"}]},
    {"name": "symbol", "type": "function", "stateMutability": "view", "inputs": [], "outputs": [{"type": "string"}]},
    {"name": "getLockedAmount", "type": "function", "stateMutability": "view", "inputs": [{"name": "a", "type": "address"}], "outputs": [{"type": "uint256"}]},
    {"name": "teleportAtomic", "type": "function", "stateMutability": "nonpayable", "inputs": [
        {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"},
        {"name": "chainId", "type": "uint256"},
    ], "outputs": [{"type": "bool"}]},
]
EP_ABI = [
    {"name": "resourceIdToContractAddress", "type": "function", "stateMutability": "view", "inputs": [{"name": "r", "type": "bytes32"}], "outputs": [{"type": "address"}]},
]

op = Account.from_key(args.private_key)
bankB_user = Web3.to_checksum_address("0x000000000000000000000000000000000000bA0B")
compC_user = Web3.to_checksum_address("0x000000000000000000000000000000000000c00C")
RID = bytes.fromhex(args.resource_id.replace("0x", ""))
tokenA = w3["A"].eth.contract(address=Web3.to_checksum_address(args.token_a), abi=ERC20_ABI)
ep = {k: w3[k].eth.contract(address=Web3.to_checksum_address(args.endpoint), abi=EP_ABI) for k in ("A", "B", "C")}

def mirror(k):
    addr = ep[k].functions.resourceIdToContractAddress(RID).call()
    return None if int(addr, 16) == 0 else addr

def bal(k, tok_addr, user):
    if not tok_addr:
        return None
    return w3[k].eth.contract(address=tok_addr, abi=ERC20_ABI).functions.balanceOf(user).call()

def locked(k, tok_addr, user):
    if not tok_addr:
        return None
    try:
        return w3[k].eth.contract(address=tok_addr, abi=ERC20_ABI).functions.getLockedAmount(user).call()
    except Exception:
        return None

def send_teleport(to_addr, amount, dest_chain):
    pnh0 = w3["PNH"].eth.block_number
    c0 = w3["C"].eth.block_number
    b0 = w3["B"].eth.block_number
    nonce = w3["A"].eth.get_transaction_count(op.address)
    t0 = time.time()
    tx = tokenA.functions.teleportAtomic(to_addr, amount, dest_chain).build_transaction({
        "from": op.address,
        "nonce": nonce,
        "chainId": CHAIN["A"],
        "gas": 500000,
        "gasPrice": 0,
    })
    signed = op.sign_transaction(tx)
    txh = w3["A"].eth.send_raw_transaction(signed.raw_transaction)
    rcpt = w3["A"].eth.wait_for_transaction_receipt(txh, timeout=60)
    t1 = time.time()
    return {
        "tx_hash": Web3.to_hex(txh),
        "status": rcpt["status"],
        "block_A": rcpt["blockNumber"],
        "gas_used": rcpt["gasUsed"],
        "t_submit": t0,
        "t_receipt_A": t1,
        "latency_A_receipt_s": round(t1 - t0, 3),
        "pnh_start": pnh0,
        "b_start": b0,
        "c_start": c0,
    }

def wait_dest(k, user, expected_min, timeout_s=45):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        m = mirror(k)
        b = bal(k, m, user) if m else None
        if b is not None and b >= expected_min:
            return time.time(), m, b
        time.sleep(0.25)
    m = mirror(k)
    return None, m, bal(k, m, user) if m else None

def spy_ledger(k, start_blk, watch_addrs, watch_tx_hashes, watch_amounts):
    w = w3[k]
    end_blk = w.eth.block_number
    m = mirror(k)
    tx_lookups = {}
    for h in watch_tx_hashes:
        found = False
        try:
            found = w.eth.get_transaction(h) is not None
        except Exception:
            found = False
        tx_lookups[h] = found

    needles = {a[2:].lower(): "addr:" + a for a in watch_addrs}
    for amt in watch_amounts:
        needles[format(amt, "064x")] = "amount:" + str(amt)

    raw_hits = []
    txs_scanned = 0
    for n in range(max(0, start_blk), end_blk + 1):
        blk = w.eth.get_block(n, full_transactions=True)
        for tx in blk.transactions:
            txs_scanned += 1
            inp = Web3.to_hex(tx["input"]).lower()
            for nd, lab in needles.items():
                if nd in inp:
                    raw_hits.append({"block": n, "tx": Web3.to_hex(tx["hash"]), "match": lab})

    bals = {a: bal(k, m, a) for a in watch_addrs}
    lcks = {a: locked(k, m, a) for a in watch_addrs}
    detected = (
        any(tx_lookups.values())
        or len(raw_hits) > 0
        or any(isinstance(v, int) and v > 0 for v in bals.values())
        or any(isinstance(v, int) and v > 0 for v in lcks.values())
    )
    return {
        "chain_id": w.eth.chain_id,
        "blocks_scanned": [max(0, start_blk), end_blk],
        "txs_scanned": txs_scanned,
        "mirror_token_address": m,
        "tx_lookups_found": tx_lookups,
        "raw_block_scan_hits": raw_hits,
        "balanceOf": bals,
        "lockedAmount": lcks,
        "detected_anything": detected,
    }

def pnh_scan(start_blk, end_blk, watch_addrs, watch_amounts):
    w = w3["PNH"]
    needles = {a[2:].lower(): "addr:" + a for a in watch_addrs}
    for amt in watch_amounts:
        needles[format(amt, "064x")] = "amount:" + str(amt)
    txs = []
    addr_hits = []
    amt_hits = []
    for n in range(start_blk, end_blk + 1):
        blk = w.eth.get_block(n, full_transactions=True)
        for tx in blk.transactions:
            inp = Web3.to_hex(tx["input"]).lower()
            txs.append({"block": n, "hash": Web3.to_hex(tx["hash"]), "input_bytes": (len(inp) - 2) // 2})
            for nd, lab in needles.items():
                if nd in inp:
                    (addr_hits if lab.startswith("addr:") else amt_hits).append({"block": n, "tx": Web3.to_hex(tx["hash"]), "match": lab})
    return {
        "blocks": [start_blk, end_blk],
        "tx_count": len(txs),
        "plaintext_addr_hits": len(addr_hits),
        "plaintext_amount_word_hits": len(amt_hits),
    }

def gov_get(path):
    for prefix in ("/api", ""):
        try:
            with urllib.request.urlopen(GOV + prefix + path, timeout=10) as r:
                return json.loads(r.read())
        except Exception:
            pass
    return None

# 1. Bank A -> Bank B private settlement: 1,000,000 BUSD
AMOUNT_AB = 1_000_000
print(f"[1/4] Settling {AMOUNT_AB:,} BUSD privately Bank A -> Bank B...", flush=True)
s_ab = send_teleport(bankB_user, AMOUNT_AB, CHAIN["B"])
tB, mB, bB = wait_dest("B", bankB_user, AMOUNT_AB)
pnh_end_ab = w3["PNH"].eth.block_number
lat_ab = round(tB - s_ab["t_submit"], 3) if tB else None
bal_A_after = tokenA.functions.balanceOf(op.address).call()
sup_A_after = tokenA.functions.totalSupply().call()
print(f"      Bank A free={bal_A_after:,} totalSupply={sup_A_after:,} | Bank B mirror={mB} balance={bB} (e2e={lat_ab}s)", flush=True)

# 2. Spy test on Competitor C vs Bank B + PNH plaintext scan
print("[2/4] Running Competitor C spy check + PNH plaintext scan...", flush=True)
spy_C_after_AB = spy_ledger("C", 0, [bankB_user], [s_ab["tx_hash"]], [AMOUNT_AB])
spy_B_after_AB = spy_ledger("B", s_ab["b_start"], [bankB_user], [s_ab["tx_hash"]], [AMOUNT_AB])
pnh_ab = pnh_scan(s_ab["pnh_start"], pnh_end_ab, [bankB_user], [AMOUNT_AB])
print(f"      Competitor C detected_anything={spy_C_after_AB['detected_anything']} | Bank B detected={spy_B_after_AB['detected_anything']} | PNH plaintext_addr_hits={pnh_ab['plaintext_addr_hits']}", flush=True)

# 3. Query Auditor / Governance API (wait briefly for listener indexing)
print("[3/4] Querying Auditor / Governance API (:9100)...", flush=True)
time.sleep(4)
participants = gov_get("/participants")
transactions = gov_get("/transactions")
tokens_gov = gov_get("/tokens")
# Count records referencing Bank B or 1,000,000 in Auditor API
tx_list = transactions if isinstance(transactions, list) else (transactions.get("data") if isinstance(transactions, dict) else [])
if not isinstance(tx_list, list):
    tx_list = []
auditor_sees_bankB = any(bankB_user.lower() in json.dumps(x).lower() for x in tx_list)
auditor_sees_amount = any(str(AMOUNT_AB) in json.dumps(x) for x in tx_list)
print(f"      Auditor API tx_records={len(tx_list)} sees_bankB={auditor_sees_bankB} sees_1M={auditor_sees_amount}", flush=True)

# 4. Positive control: Bank A -> Competitor C (25,000 BUSD)
AMOUNT_AC = 25_000
print(f"[4/4] Running positive control: {AMOUNT_AC:,} BUSD Bank A -> Competitor C...", flush=True)
s_ac = send_teleport(compC_user, AMOUNT_AC, CHAIN["C"])
tC, mC, bC = wait_dest("C", compC_user, AMOUNT_AC, timeout_s=30)
lat_ac = round(tC - s_ac["t_submit"], 3) if tC else None
spy_C_after_AC = spy_ledger("C", 0, [compC_user, bankB_user], [s_ab["tx_hash"], s_ac["tx_hash"]], [AMOUNT_AB, AMOUNT_AC])
c_still_blind_to_B = (
    spy_C_after_AC["balanceOf"].get(bankB_user) in (0, None)
    and not any(bankB_user.lower() in h["match"].lower() for h in spy_C_after_AC["raw_block_scan_hits"])
)
print(f"      Positive control: C detected_own={spy_C_after_AC['detected_anything']} balance={bC} | C still blind to Bank B={c_still_blind_to_B}", flush=True)

result = {
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "environment": "Official Rayls Private Network 3-bank stack (rayls init --full --members 3 --public-chain local --no-blockscout) in ephemeral 4-vCPU/16GB GitHub Codespace, local loopback",
    "chain_ids": {k: w3[k].eth.chain_id for k in RPC},
    "token": {
        "symbol": tokenA.functions.symbol().call(),
        "address_on_bankA": args.token_a,
        "resource_id": args.resource_id,
        "initial_minted_supply": 5_000_000,
    },
    "actors": {
        "bankA_operator": op.address,
        "bankB_recipient": bankB_user,
        "competitorC_recipient": compC_user,
    },
    "settlement_bankA_to_bankB": {
        "amount_BUSD": AMOUNT_AB,
        "tx_hash_on_bankA": s_ab["tx_hash"],
        "status": s_ab["status"],
        "block_on_bankA": s_ab["block_A"],
        "gas_used": s_ab["gas_used"],
        "latency_bankA_receipt_s": s_ab["latency_A_receipt_s"],
        "latency_end_to_end_bankB_s": lat_ab,
        "bankA_free_balance_after": bal_A_after,
        "bankA_total_supply_after": sup_A_after,
        "bankB_mirror_token": mB,
        "bankB_balance_after": bB,
        "supply_conserved": (bal_A_after + (bB or 0)) == 5_000_000,
    },
    "competitorC_spy_test": spy_C_after_AB,
    "bankB_counterparty_check": spy_B_after_AB,
    "private_network_hub_window": pnh_ab,
    "auditor_governance_api": {
        "endpoint": GOV,
        "participants_count": len(participants) if isinstance(participants, list) else (len(participants.get("data", [])) if isinstance(participants, dict) else 0),
        "transaction_records_count": len(tx_list),
        "auditor_sees_bankB_recipient": auditor_sees_bankB,
        "auditor_sees_1M_settlement": auditor_sees_amount,
        "tokens_indexed": bool(tokens_gov),
        "sample_tx_keys": list(tx_list[0].keys()) if tx_list and isinstance(tx_list[0], dict) else [],
    },
    "positive_control_bankA_to_competitorC": {
        "amount_BUSD": AMOUNT_AC,
        "tx_hash_on_bankA": s_ac["tx_hash"],
        "status": s_ac["status"],
        "competitorC_balance_after": bC,
        "competitorC_locked_after": spy_C_after_AC["lockedAmount"].get(compC_user),
        "latency_end_to_end_C_s": lat_ac,
        "competitorC_detected_own_inbound": spy_C_after_AC["detected_anything"],
        "competitorC_still_sees_zero_bankB": c_still_blind_to_B,
    },
    "caveats": [
        "Local single-host demo stack (rayls-sovereign-cli, images :latest) running in an ephemeral GitHub Codespace — not a multi-host production WAN deployment.",
        "Governance/Auditor postgres password was aligned with the generated docker-compose.yaml (ALTER USER governance) before restarting governance containers; zero Rayls code was modified.",
        "Latency measurements are local loopback inside one VM.",
    ],
}

with open(args.out, "w") as f:
    json.dump(result, f, indent=2)
print("WROTE:", args.out, "sha256:", hashlib.sha256(open(args.out, "rb").read()).hexdigest())
