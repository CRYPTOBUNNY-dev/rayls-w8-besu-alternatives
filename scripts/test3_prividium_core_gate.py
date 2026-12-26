#!/usr/bin/env python3
"""
Test 3: ZKsync Prividium Core (matter-labs/prividium-core) Open-Source Permission Gate Inspection.
Verifies exact commit, Apache-2.0 NOTICE vs commercial offering boundary, and RPC read-gating rules
in packages/access-control/src/user-access-control.ts and apps/permissions-api/src/rpc/rpc-service.ts.
"""
import json, os, re, subprocess, time

REPO = "/workspace/rayls-w8-besu-alternatives/repos/prividium-core"
commit = subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
commit_date = subprocess.check_output(["git", "-C", REPO, "show", "-s", "--format=%ci", "HEAD"], text=True).strip()

with open(os.path.join(REPO, "NOTICE")) as f:
    notice_text = f.read().strip()

with open(os.path.join(REPO, "README.md")) as f:
    readme_head = "".join(f.readlines()[:18]).strip()

with open(os.path.join(REPO, "packages/access-control/src/user-access-control.ts")) as f:
    uac_text = f.read()

with open(os.path.join(REPO, "apps/permissions-api/src/rpc/rpc-service.ts")) as f:
    rpc_service_text = f.read()

# Extract gated RPC methods from user-access-control.ts
rpc_map_hits = re.findall(r"\['(eth_[a-zA-Z0-9_]+)',\s*'([^']+)'\]", uac_text)
# Extract handler methods referenced in rpc-service.ts
rpc_methods_in_service = sorted(set(re.findall(r"['\"]((?:eth|zks|net|web3)_[a-zA-Z0-9_]+)['\"]", rpc_service_text)))

out = {
    "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "repo_url": "https://github.com/matter-labs/prividium-core",
    "head_commit": commit,
    "head_commit_date": commit_date,
    "license": "Apache-2.0 (core proxy & permissions API only; trademark & commercial admin/user UI + managed ops excluded per README/NOTICE)",
    "notice_excerpt": notice_text[:450],
    "readme_boundary_excerpt": readme_head,
    "gated_read_rpc_permissions": [{"method": m, "permission": p} for m, p in rpc_map_hits],
    "rpc_methods_handled_in_rpc_service": rpc_methods_in_service,
    "architectural_contrast_with_plain_besu": (
        "Plain Besu 26.11.3 exposes eth_getLogs, eth_getTransactionByHash, eth_getTransactionReceipt, and eth_call "
        "to any node/RPC caller in plaintext. Prividium Core places an authenticated Fastify JSON-RPC proxy in front "
        "of the sequencer/chain and gates read methods via role-based permissions (Permix), blocking unauthorized "
        "organization callers from unrestricted eth_getLogs / receipt reads — while the underlying sequencer/operator "
        "still holds full ledger state."
    )
}

out_path = "/workspace/rayls-w8-besu-alternatives/evidence/test3_prividium_core_gate.json"
with open(out_path, "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
