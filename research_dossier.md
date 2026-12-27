# Research Dossier: What are the alternatives to Hyperledger Besu for banks?

- **Quest:** Rayls Rail — December Week 4 Deep Answer (Dec 21 – Dec 27, 2026)
- **Exact Title / Question:** `What are the alternatives to Hyperledger Besu for banks?`
- **Verified Date:** Saturday, December 26, 2026 (IST / UTC)
- **Submission Deadline:** Sunday, December 27, 2026, 23:59 UTC (Monday, December 28, 2026, 05:29 AM IST)
- **UTM Rule:** Every `rayls.com` and `docs.rayls.com` URL below carries `?utm_content=cryptobunny`.
- **Framing Rules Verified:**
  - Privacy framed as **"shielded from the public, not from the auditor"** (never "anonymous", "untraceable", or mixer framing).
  - **Enygma Public** explicitly labeled as a **testnet pilot** on test tokens (not mainnet).
  - Compliance-officer tone: fair to every alternative, zero price/token/APY talk, zero team tags.

---

## 1. Executive Answer (First Two Sentences Pattern)

Banks moving beyond plain Hyperledger Besu have three clear paths: **keep Besu as a base ledger and add an institutional privacy or interoperability layer** (Rayls Private Networks, Kaleido Paladin, Polygon CDK Besu, or ZKsync Prividium), **swap the EVM client or network** (Nethermind, Avalanche Evergreen L1s — while avoiding archived GoQuorum), or **leave the EVM entirely** for native sub-transaction or channel-based privacy (Canton Network, Hyperledger Fabric, or R3 Corda). The choice hinges on why a bank is replacing plain Besu — especially since Besu **v25.6.0 (June 4, 2025)** permanently removed built-in Tessera private transactions (`#8369`) and onchain permissioning (`#8597`), leaving standard Besu QBFT networks with plaintext visibility across every node.

---

## 2. Why Banks Look for Besu Alternatives Today (The v25.6.0 Turning Point)

- **Fact:** On **September 24, 2024**, the Besu Maintainers announced the sunsetting of Tessera privacy and smart-contract-based permissioning to streamline Besu's codebase.
  - Primary source: [Sunsetting Tessera and Simplifying Besu — LF Decentralized Trust (Sep 24, 2024)](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu)
- **Fact:** On **June 4, 2025**, **Hyperledger Besu v25.6.0** shipped breaking changes removing:
  - **Tessera Privacy feature** (`#8369`)
  - **Onchain permissioning** (`#8597`)
  - Primary source: [Hyperledger Besu Release v25.6.0 — GitHub](https://github.com/besu-eth/besu/releases/tag/25.6.0)
- **Implication for banks:** Modern Besu (including **v26.11.3**, verified locally today) remains a rock-solid enterprise EVM client with QBFT consensus and local-config node/account allowlists, **but every transaction on a shared Besu ledger is readable in plaintext by every participating node**. Banks needing interbank confidentiality, regulatory auditability, or public-liquidity bridges must either layer something on top of Besu or move to another stack.

---

## 3. Verified Taxonomy of Bank Alternatives to Hyperledger Besu (as of Dec 26, 2026)

### Path A — Keep Besu (or EVM), Change the Privacy & Interoperability Layer

| Alternative | Architecture & Privacy Model | Auditability / Governance | Key Institutional Evidence (Verified Dec 26, 2026) | License / Commercial Note |
|---|---|---|---|---|
| **Rayls Private Networks (Sovereign + Hub + Enygma)** | Each bank runs its own **Rayls Sovereign chain** (Axyl EVM node + local ERC-20 balances). Cross-bank messages settle through a central **Hyperledger Besu Private Network Hub** using **Enygma Sovereign** (Pedersen commitments + Groth16 ZK proofs). Optional bridge to **Rayls Public Chain** (Chain ID `72957`, Axyl on Reth, gas token `USDr`). | **"Shielded from the public, not from the auditor."** Operator/auditor holds encrypted view keys registered in `ParticipantStorageV1`, decrypting cross-chain Hub records in real time without spending rights; intra-bank activity never leaves the bank's Sovereign chain. | **Núclea** (Brazil's bank-owned FMI, 48 banks, 100% of Brazilian boleto registrations) has tokenised receivables in production on a Rayls Private Network since **June 2024**, approaching **R$1 billion** tokenised ([AMA recap Dec 11, 2025](https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_content=cryptobunny); [Case study](https://www.rayls.com/case-studies/nuclea?utm_content=cryptobunny)). **Enygma Public** is live as a **testnet pilot** on Rayls Testnet (`7295799`, test tokens only). | Open-source contracts (`raylsnetwork/rayls-sovereign-contracts`, **Apache-2.0**, commit `ed886388`). |
| **Kaleido + Paladin** | Pluggable programmable privacy layer sitting on top of Besu/EVM. Modular privacy domains: **NOTO** & **PENTE** (standard Ethereum crypto, unaffected by Dec 6, 2026 EF BN254 advisory), **ZETO** & **RAILGUN** (ZK domains), **PANURUS** (BN254 + BLS12-381). Supports atomic cross-domain settlement. | Domain-level private state + selective disclosure to authorized counterparties/auditors. | **Paladin v1.0.0** released **June 25, 2026** (latest pre-release `v1.0.1-rc.2` on Dec 16, 2026). Kaleido serves as technology partner for **BIS Project Agorá** (40+ financial institutions) and **MAS Project Guardian**. | **Apache-2.0** under LF Decentralized Trust (`LFDT-Paladin/paladin`); Kaleido offers managed enterprise platform. |
| **Polygon CDK Besu** | Launches a private **Hyperledger Besu QBFT** chain natively connected to **Agglayer** from block 1, settling cross-chain transfers against ZK proofs on Ethereum without custom multisig bridges. | Standard Besu permissioned validator governance + ZK bridge security via Agglayer. | Announced **October 19, 2026** ([Polygon Blog](https://polygon.technology/blog/introducing-cdk-besu)). Solves the "isolated private Besu island" liquidity problem rather than intra-chain transaction hiding. | Open-source CDK runbook on GitHub; Besu base is Apache-2.0. |
| **ZKsync Prividium** | Modular 3-part stack (**Prividium Commander** control plane, **Prividium Connect** cross-chain, **Prividium Ledger** ZK rollup). Can sit in front of an existing private chain or Besu via an authenticated JSON-RPC proxy (`prividium-core`) that gates read/write methods by role/JWT. | Role-based RPC access control (`Permix`) + audit logs; sequencer/operator sees full ledger state unless paired with ZK Ledger. | Matter Labs published unified stack overview on **December 8, 2026** ([Prividium Blog](https://prividium.com/newsroom/prividium-one-stack-institutional-finance)). | `matter-labs/prividium-core` is **Apache-2.0** (commit `4f1347d8`), but README/NOTICE explicitly exclude admin/user web UI, ops tooling, and managed service (commercial offering + trademark restriction). |

### Path B — Swap the EVM Client or Permissioned EVM Network

| Alternative | Architecture & Privacy Model | Auditability / Governance | Key Institutional Evidence (Verified Dec 26, 2026) | Status / Caveat |
|---|---|---|---|---|
| **Nethermind Client** | High-performance .NET Ethereum execution client; institutions run compliance/risk filters directly at their own node before broadcast (address allowlists, contract blocks) to access public Ethereum liquidity safely. | Node-level institutional compliance & evidence logging (no protocol-level privacy on public Ethereum). | **UBS + Nethermind** completed two Ethereum compliance PoCs (announced **June 23, 2026**; technical writeup **Sep 21, 2026**, [Nethermind Blog](https://www.nethermind.io/blog/compliance-on-ethereum-ubs)). | Best for compliant *public* Ethereum access, not private interbank settlement. |
| **Avalanche Evergreen L1s** | Sovereign permissioned EVM L1s with built-in validator-set permissioning and contract/tx allowlist precompiles, interoperable via ICM/Warp messaging. | Built-in precompile allowlists; standard EVM plaintext state within the L1 unless paired with a privacy layer. | **J.P. Morgan Onyx** (Project Guardian PoC), **ANZ + Chainlink**, and **Spruce** institutional testnet ([Evergreen](https://evergreen.avax.network/), [Builder Hub](https://build.avax.network/docs/avalanche-l1s)). | Strong permissioning & finality; intra-L1 state remains plaintext to L1 validators. |
| **GoQuorum (Avoid for new builds)** | Historical go-ethereum fork with Tessera privacy. | Deprecated. | **Officially archived** by Consensys: *"GoQuorum is no longer actively maintained or supported by Consensys... We do not recommend using GoQuorum for new projects."* ([Consensys/quorum README](https://github.com/Consensys/quorum)). | **Do not choose for new bank deployments.** |

### Path C — Leave the EVM Entirely

| Alternative | Architecture & Privacy Model | Auditability / Governance | Key Institutional Evidence (Verified Dec 26, 2026) | Tradeoff vs. Besu/EVM |
|---|---|---|---|---|
| **Canton Network** | Network of independent participant nodes synced via BFT synchronizers running **Daml** smart contracts with native **sub-transaction privacy** (only stakeholders on a contract receive its payload). | Regulator/observer parties can be added per-contract or via participant-level audit views. | **DTCC + Digital Asset** partnered (**Dec 17, 2025**) to tokenize DTC-custodied U.S. Treasury securities on Canton ([Press Release](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network)); **Broadridge DLR** repo settlement. | Requires rewriting Solidity/ERC-20 logic into **Daml**; no native EVM/DeFi composability. |
| **Hyperledger Fabric** | Permissioned non-EVM DLT with **channels** and **Private Data Collections (PDCs)** for bilateral/multilateral confidentiality. | Fine-grained MSP/X.509 identity governance and channel-level auditor peers. | **Eurosystem launched Project Pontes** on **September 21, 2026**, linking market DLT platforms to central bank money ([ECB Press Release](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html)); widely used across LFDT institutional deployments. | Non-EVM chaincode (Go/Java/TS); no native Ethereum wallet/ERC-20/DeFi compatibility. |
| **R3 Corda** | UTXO-style permissioned DLT with point-to-point need-to-know data distribution and notary-based finality. | Point-to-point ledger with explicit regulatory observer nodes. | **Project Helvetia Phase III** (SIX + Swiss National Bank live wholesale CHF CBDC settlement, [R3](https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement)); 2026 Solana bridge initiative. | Non-EVM (Kotlin/Java CorDapps); separate tooling from Ethereum ecosystem. |

---

## 4. Hands-On Reproducible Verification Suite (Executed Dec 26, 2026)

All scripts live in `/workspace/rayls-w8-besu-alternatives/scripts/` and raw JSON outputs in `/workspace/rayls-w8-besu-alternatives/evidence/`.

### Side-by-Side "Who Can Read What?" Matrix (Verified Locally & Live on Dec 26, 2026)

| Stack Tested | Execution Environment | Bank A (Sender) | Bank B (Receiver) | Competitor Bank C (Uninvolved Peer) | Auditor / Operator View |
|---|---|---|---|---|---|
| **Plain Hyperledger Besu 26.11.3 (QBFT)** | Local 1-validator QBFT (`chainId 13372026`), `BankUSD` ERC-20 | Sees full tx & balances | Sees full tx & balances | **SEES EVERYTHING IN PLAINTEXT** (`Transfer(BankA, BankB, 1,000,000 bUSD)`, both balances `4M`/`1M`, calldata `0xa9059cbb...`). `eea_sendRawTransaction` & `priv_*` return `-32601 Method not found`. | Sees full plaintext ledger |
| **Rayls Private Network (Sovereign + Besu Hub + Enygma)** + **Enygma Public Testnet Pilot** | Open-source `rayls-sovereign-contracts` (`ed886388`) + Live Mainnet (`72957`) + Live Testnet Pilot (`7295799`) | Sees own Sovereign ERC-20 + cross-chain tx | Sees own Sovereign ERC-20 + cross-chain tx | **Payment stays shielded.** On live Enygma Public testnet pilot (`tx 0x4dee8147...`), the payment shows no sender, receiver or amount. The only plaintext `Transfer` logs are three RLS gas fee payouts. Intra-bank Sovereign activity never touches Hub. | **Sees cross-chain records via encrypted view keys** (`ParticipantStorageV1`, read-only, cannot spend). **"Shielded from the public, not from the auditor."** |
| **ZKsync Prividium Core** | Open-source `matter-labs/prividium-core` (`4f1347d8`) | Allowed via role-gated RPC proxy | Allowed via role-gated RPC proxy | **BLOCKED AT RPC PROXY.** `user-access-control.ts` gates `eth_getLogs`, `eth_getBlockByNumber`, `eth_getTransactionByHash`, `eth_getTransactionReceipt` behind zone/role permissions. | Sequencer / zone admin holds full ledger state |
| **Canton Open Source 3.8.1 (Non-EVM Benchmark)** | Local 3-participant BFT synchronizer (`BankA`, `BankB`, `CompetitorC`) | Sees all **10/10** bilateral USD IOUs | Sees all **10/10** bilateral USD IOUs | **SEES 0/10** (party ACS = `0`, node-operator ACS = `0`). After control contract, sees `1` control and still `0/10` private IOUs. Median commit: `944.1 ms`. | Visible only to designated observer/regulator parties |

### Exact Measured Artifacts (Raw JSON Files Saved)
1. **`evidence/test1_besu_plain_qbft.json`**
   - Client: `besu/v26.11.3/linux-x86_64/openjdk-java-25`
   - Removed RPC probes: `eea_sendRawTransaction` -> `-32601 Method not found`, `priv_getPrivacyPrecompileAddress` -> `-32601 Method not found`
   - Contract `BankUSD`: `0xE1a321319C6f37924d5F8f0598C3aCcef697B9ED` (block `2`, deploy `4,271 ms`)
   - Settlement tx: `0x82a21a0afc0c6da80eb75a3904b0fef718bff5b1b3ead4cc8384343df23c0714` (block `10`, `1,000,000 bUSD`, gas `52,350`, `4,132 ms`)
   - Competitor C read: `can_read_transfer_event_plaintext = true`, Bank A = `4,000,000`, Bank B = `1,000,000`.
2. **`evidence/test2_rayls_live_and_sovereign.json`**
   - Mainnet (`https://mainnet-rpc.rayls.com`, chainId `72957`): client `1.5.3 (6611b476...)`, block `17,232,372` (`2026-12-26T07:33:06Z`), 20-block avg cadence `1.3 s`, TokenOne vault `0x870c2c4cfAf895f55163385813164E5808AE7029` live (`11,565` bytes).
   - Testnet Enygma Public Pilot (`https://testnet-rpc.rayls.com`, chainId `7295799`): client `1.6.0 (5e145669...)`, block `30,337,326`, `EnygmaRelay` `0x57029f958917c80db8cce0ab02d380fe9778b6c3`, live shielded `relay` tx `0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087` (block `30,237,439`, Dec 25, 2026) with `Nullifier`, `Commitment` and `EncryptedNote` events for the shielded payment, plus `FeePaidOut`, `FeeSettled` and three RLS gas fee `Transfer` logs (154.56 RLS from the shared vault to the relay, then 20.16 and 134.4 split by the relay).
   - Open-source repo `raylsnetwork/rayls-sovereign-contracts` (Apache-2.0, commit `ed8863885c8ed5d5d317d47a34c063907192687a`, Oct 15, 2026): `ParticipantStorageV1.sol`, `EnygmaManagerV1.sol`, `EnygmaTokenManagerV1.sol`, `RaylsAccessManagerV1.sol`, `DvpSettlement.sol`.
3. **`evidence/test3_prividium_core_gate.json`**
   - Open-source repo `matter-labs/prividium-core` (Apache-2.0 core proxy only, commit `4f1347d8b42928777afad8902300037e3fbf54e5`, Nov 12, 2026).
   - Verified 4 gated read RPC methods in `packages/access-control/src/user-access-control.ts`: `eth_getBlockByNumber`, `eth_getLogs`, `eth_getTransactionByHash`, `eth_getTransactionReceipt`.
4. **`evidence/test4_canton_subtx_privacy.json`**
   - Local Canton Open Source `3.8.1` (`2026-12-26T07:40:11Z`, 3 participants on 1 BFT synchronizer).
   - `10` bilateral USD IOUs created between Bank A and Bank B: median commit `944.1 ms` (min `758.4 ms`, max `1998.4 ms`).
   - Bank A sees `10`, Bank B sees `10`, Competitor C sees `0` (party & node-operator ACS both `0`; `1` after positive control contract, still `0` of private IOUs).

---

## 5. Honest Scope & Limitations (For Compliance-Officer Credibility)
- **Local Besu & Canton runs** are single-host loopback benchmarks (1-validator QBFT Besu, in-memory 3-participant Canton) — they prove **visibility and API semantics**, not multi-region production throughput.
- **Rayls Private Network Hub / Sovereign node** requires a multi-component Docker/Kubernetes operator stack (not available in this containerless box), so we verified Rayls via **three complementary primary artifacts**: (1) live Rayls Public Chain Mainnet `72957` RPC, (2) live **Enygma Public testnet pilot** `7295799` shielded receipt inspection (explicitly labeled as a testnet pilot on test tokens), and (3) direct source inspection of the Apache-2.0 `raylsnetwork/rayls-sovereign-contracts` repository.
- **Prividium Core** requires PostgreSQL + a ZKsync sequencer for a live HTTP proxy server; we verified its exact Apache-2.0 vs. commercial boundary and Permix RPC read-gating rules directly from `matter-labs/prividium-core` commit `4f1347d8`.

---

## 6. Primary Source URLs (All Verified Dec 26, 2026)

### Rayls (with `?utm_content=cryptobunny`)
- Rayls Private Networks: https://docs.rayls.com/docs/rayls-private-networks?utm_content=cryptobunny
- Private Network Hub: https://docs.rayls.com/docs/private-network-hub?utm_content=cryptobunny
- Private Network Technical Architecture: https://docs.rayls.com/docs/private-network-architecture?utm_content=cryptobunny
- How Enygma Works: https://docs.rayls.com/docs/how-enygma-works?utm_content=cryptobunny
- Auditing: https://docs.rayls.com/docs/auditing?utm_content=cryptobunny
- Enygma Public (Testnet Pilot): https://docs.rayls.com/docs/enygma-public?utm_content=cryptobunny
- Public Chain Reference: https://docs.rayls.com/docs/public-chain-reference?utm_content=cryptobunny
- Núclea Case Study: https://www.rayls.com/case-studies/nuclea?utm_content=cryptobunny
- Núclea AMA Recap (Dec 11, 2025): https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_content=cryptobunny
- Rayls Sovereign Contracts (GitHub, Apache-2.0): https://github.com/raylsnetwork/rayls-sovereign-contracts
- Rayls Mainnet Explorer: https://explorer.rayls.com/
- Rayls Testnet Explorer (Enygma Public Pilot): https://testnet-explorer.rayls.com/tx/0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087

### Besu & Alternatives
- Hyperledger Besu v25.6.0 Release (June 4, 2025): https://github.com/besu-eth/besu/releases/tag/25.6.0
- Sunsetting Tessera & Simplifying Besu (Sep 24, 2024): https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu
- Kaleido Paladin Overview: https://www.kaleido.io/paladin
- LFDT Paladin GitHub & Releases (v1.0.0 June 25, 2026): https://github.com/LFDT-Paladin/paladin/releases
- Polygon CDK Besu Announcement (Oct 19, 2026): https://polygon.technology/blog/introducing-cdk-besu
- ZKsync Prividium Unified Stack (Dec 8, 2026): https://prividium.com/newsroom/prividium-one-stack-institutional-finance
- Prividium Core GitHub (Apache-2.0 proxy): https://github.com/matter-labs/prividium-core
- Nethermind + UBS Ethereum Compliance PoC (Sep 21, 2026): https://www.nethermind.io/blog/compliance-on-ethereum-ubs
- Avalanche Evergreen L1s: https://evergreen.avax.network/ and https://build.avax.network/docs/avalanche-l1s
- GoQuorum Archived Repo: https://github.com/Consensys/quorum
- DTCC + Digital Asset on Canton Network (Dec 17, 2025): https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network
- Eurosystem Project Pontes Launch (Sep 21, 2026): https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html
- R3 Corda Project Helvetia Phase III: https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement
