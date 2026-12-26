# What are the alternatives to Hyperledger Besu for banks?

Banks moving beyond plain Hyperledger Besu have three clear paths: keep Besu as a base ledger and add an institutional privacy or interoperability layer (Rayls Private Networks, Kaleido Paladin, Polygon CDK Besu, or ZKsync Prividium), swap the EVM client or network (Nethermind or Avalanche Evergreen L1s, while avoiding archived GoQuorum), or leave the EVM entirely for native sub-transaction or channel-based privacy (Canton Network, Hyperledger Fabric, or R3 Corda). The right choice depends on why a bank is replacing plain Besu, especially after [Hyperledger Besu v25.6.0](https://github.com/besu-eth/besu/releases/tag/25.6.0) (June 4, 2025) permanently removed Tessera private transactions (`#8369`) and onchain permissioning (`#8597`), leaving standard Besu QBFT networks with plaintext visibility across every participating node.

![What are the alternatives to Hyperledger Besu for banks?](https://cryptobunny-dev.github.io/rayls-w8-besu-alternatives/assets/cover.png)

## Why banks are re-evaluating plain Hyperledger Besu

Hyperledger Besu remains a dependable Apache-2.0 enterprise Ethereum client with QBFT consensus and local-config node and account allowlists. What changed is its built-in privacy story. On September 24, 2024, the Besu maintainers announced the [sunsetting of Tessera and simplification of Hyperledger Besu](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu). Eight months later, on June 4, 2025, [Besu v25.6.0](https://github.com/besu-eth/besu/releases/tag/25.6.0) removed both the Tessera privacy integration (`#8369`) and smart-contract onchain permissioning (`#8597`).

For a bank compliance officer or enterprise architect, that leaves a direct gap: on a plain Besu QBFT network, every participating peer can read every counterparty's ERC-20 transfers, balances, and transaction calldata in plaintext. If Bank A settles $1,000,000 to Bank B on a shared Besu ledger, Competitor Bank C sees the exact sender, receiver, and amount. Banks that need interbank confidentiality, regulatory auditability, or a controlled bridge to public liquidity now have to pick one of three architectural paths.

## Path 1: Keep Besu (or the EVM) and add a privacy or interoperability layer

Most banks with existing Solidity teams and ERC-20 tokenization workflows do not want to rewrite their smart contracts from scratch. Path 1 keeps EVM compatibility and solves confidentiality, auditability, or liquidity isolation in a dedicated layer.

### Rayls Private Networks (Sovereign EVM + Besu Hub + Enygma)

[Rayls Private Networks](https://docs.rayls.com/docs/rayls-private-networks?utm_content=cryptobunny) keep Hyperledger Besu where it excels while isolating bank state. Under the [Private Network Technical Architecture](https://docs.rayls.com/docs/private-network-architecture?utm_content=cryptobunny), each financial institution operates its own **Rayls Sovereign chain** (an Axyl EVM node holding local ERC-20 balances). Cross-bank messages and settlements route through a central [Private Network Hub](https://docs.rayls.com/docs/private-network-hub?utm_content=cryptobunny) built on Hyperledger Besu using [Enygma](https://docs.rayls.com/docs/how-enygma-works?utm_content=cryptobunny), which combines Pedersen commitments with Groth16 zero-knowledge proofs.

From a compliance standpoint, Rayls follows a clear principle: transactions are **shielded from the public, not from the auditor**. As documented in the [Rayls Auditing guide](https://docs.rayls.com/docs/auditing?utm_content=cryptobunny), the network operator or regulator holds encrypted view keys registered in `ParticipantStorageV1`, allowing real-time decryption of cross-chain Hub records without any spending rights, while intra-bank activity never leaves the bank's Sovereign chain. Institutions that later want regulated access to public liquidity can connect to the [Rayls Public Chain](https://docs.rayls.com/docs/public-chain-reference?utm_content=cryptobunny) (Chain ID `72957`, Axyl on Reth, gas token `USDr`).

In production, [Núclea](https://www.rayls.com/case-studies/nuclea?utm_content=cryptobunny) (Brazil's bank-owned financial market infrastructure serving 48 banks and handling 100% of Brazilian boleto registrations) has tokenised receivables on a Rayls Private Network since June 2024, approaching R$1 billion tokenised according to the [December 11, 2025 Núclea AMA recap](https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_content=cryptobunny). Separately, [Enygma Public](https://docs.rayls.com/docs/enygma-public?utm_content=cryptobunny) is live as a **testnet pilot** on Rayls Testnet (Chain ID `7295799`, test tokens only, not mainnet). Rayls' core sovereign contracts are published under Apache-2.0 at [raylsnetwork/rayls-sovereign-contracts](https://github.com/raylsnetwork/rayls-sovereign-contracts).

### Kaleido + Paladin

[Kaleido Paladin](https://www.kaleido.io/paladin) (governed under LF Decentralized Trust at [LFDT-Paladin/paladin](https://github.com/LFDT-Paladin/paladin/releases)) is an Apache-2.0 programmable privacy layer built to run on top of Hyperledger Besu and EVM chains. Instead of locking banks into one cryptographic scheme, Paladin provides pluggable privacy domains: **NOTO** and **PENTE** (standard Ethereum cryptography), **ZETO** and **RAILGUN** (zero-knowledge domains), and **PANURUS** (BN254 and BLS12-381), with atomic cross-domain settlement and selective disclosure for auditors. Paladin reached **v1.0.0 on June 25, 2026** (with `v1.0.1-rc.2` on December 16, 2026). Kaleido also serves as a technology partner for **BIS Project Agorá** (40+ financial institutions) and **MAS Project Guardian**, making Paladin a strong fit for consortiums that want modular Besu privacy with optional managed enterprise operations.

### Polygon CDK Besu

Announced on October 19, 2026, [Polygon CDK Besu](https://polygon.technology/blog/introducing-cdk-besu) launches a private Hyperledger Besu QBFT chain connected natively to **Agglayer** from block 1, settling cross-chain transfers via Ethereum zero-knowledge proofs instead of custom multisig bridges. Its focus is important to distinguish: CDK Besu solves the "isolated private Besu island" liquidity problem rather than hiding intra-chain transactions from other validators on the same private chain.

### ZKsync Prividium

On December 8, 2026, Matter Labs outlined the unified [ZKsync Prividium institutional stack](https://prividium.com/newsroom/prividium-one-stack-institutional-finance), organized into three components: **Prividium Commander** (control plane), **Prividium Connect** (cross-chain), and **Prividium Ledger** (ZK rollup). At the access layer, [matter-labs/prividium-core](https://github.com/matter-labs/prividium-core) acts as an authenticated JSON-RPC proxy that enforces role-based permissions via Permix before forwarding requests. Banks evaluating Prividium should note the licensing boundary documented in its own repository: the `prividium-core` proxy is Apache-2.0, whereas the admin and user web UI, operational tooling, and managed service are excluded as commercial offerings.

## Path 2: Swap the EVM client or permissioned EVM network

### Nethermind Client

For institutions that want compliant access to **public Ethereum** rather than a private interbank ledger, the .NET-based Nethermind client enables node-level compliance filters and risk checks before transactions are broadcast. On September 21, 2026, Nethermind published the technical writeup of its [two Ethereum compliance PoCs with UBS](https://www.nethermind.io/blog/compliance-on-ethereum-ubs) (originally announced June 23, 2026). Nethermind provides strong node-level audit logging and address screening, though public Ethereum transactions remain visible on L1 once broadcast.

### Avalanche Evergreen L1s

[Avalanche Evergreen L1s](https://evergreen.avax.network/) (detailed in the [Avalanche L1s documentation](https://build.avax.network/docs/avalanche-l1s)) let institutions deploy sovereign permissioned EVM chains with native validator permissioning, contract and transaction allowlist precompiles, and cross-L1 Warp/ICM messaging. Institutional pilots include J.P. Morgan Onyx (Project Guardian PoC), ANZ with Chainlink, and the Spruce testnet. Like plain Besu, however, intra-L1 transaction state remains plaintext to the L1's own validators unless paired with an external privacy layer.

### GoQuorum (Avoid for new bank builds)

Legacy documentation still mentions GoQuorum as a Besu alternative. Banks should rule it out for new deployments: Consensys has [officially archived Consensys/quorum](https://github.com/Consensys/quorum) and explicitly states that GoQuorum is no longer actively maintained or supported and is not recommended for new projects.

## Path 3: Leave the EVM entirely

When a bank prioritizes protocol-native need-to-know data distribution over Solidity and ERC-20 compatibility, three non-EVM platforms lead institutional adoption:

- **Canton Network:** Independent participant nodes synchronized by BFT synchronizers running **Daml** smart contracts with native sub-transaction privacy (only stakeholders on a contract receive its payload, while regulators can be added as observer parties). On December 17, 2025, [DTCC and Digital Asset partnered](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network) to tokenize DTC-custodied U.S. Treasury securities on Canton, alongside Broadridge's DLR repo platform. The tradeoff is leaving Solidity and native EVM DeFi composability behind.
- **Hyperledger Fabric:** A permissioned non-EVM DLT using channels, Private Data Collections (PDCs), and X.509/MSP identity governance, with chaincode written in Go, Java, or TypeScript. Institutional momentum continues across central bank and FMI work, including the Eurosystem's [Project Pontes launch on September 21, 2026](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html), linking market DLT platforms to central bank money.
- **R3 Corda:** A UTXO-style permissioned ledger using point-to-point data distribution, notary finality, and regulatory observer nodes (written in Kotlin/Java), proven in live wholesale CHF CBDC settlement during [SIX and Swiss National Bank's Project Helvetia Phase III](https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement).

![Bank Alternatives to Hyperledger Besu Full Comparison](https://cryptobunny-dev.github.io/rayls-w8-besu-alternatives/assets/alternatives_comparison.png)

## Hands-on verification: the "Who Can Read What?" test (Dec 26, 2026)

Marketing brochures rarely show what an uninvolved competitor peer actually sees on the wire. On December 26, 2026, we ran four reproducible checks across plain Hyperledger Besu, Rayls, ZKsync Prividium Core, and Canton Open Source. All scripts, raw JSON outputs, and SHA-256 checksums are published at [CRYPTOBUNNY-dev/rayls-w8-besu-alternatives](https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives).

![Hands-On Who Can Read What Verification Matrix](https://cryptobunny-dev.github.io/rayls-w8-besu-alternatives/assets/who_can_read_matrix.png)

### Test 1: Plain Hyperledger Besu 26.11.3 (Local QBFT)

We booted a local Hyperledger Besu `26.11.3` QBFT node (`besu/v26.11.3/linux-x86_64/openjdk-java-25`, Chain ID `13372026`) and queried both legacy Tessera privacy RPCs before deploying a `BankUSD` ERC-20 contract at `0xE1a321319C6f37924d5F8f0598C3aCcef697B9ED` (block `2`, deploy time `4,271 ms`).

- **Removed privacy RPCs confirmed:** Both `eea_sendRawTransaction` and `priv_getPrivacyPrecompileAddress` returned `-32601 Method not found`.
- **Plaintext settlement confirmed:** Bank A settled `1,000,000 bUSD` to Bank B in tx `0x82a21a0afc0c6da80eb75a3904b0fef718bff5b1b3ead4cc8384343df23c0714` (block `10`, status `1`, gas used `52,350`, `4,132 ms`).
- **Competitor Bank C read check:** Querying the node as Competitor Bank C returned `can_read_transfer_event_plaintext = true`, showing Bank A's remaining balance (`4,000,000 bUSD`), Bank B's received balance (`1,000,000 bUSD`), and the raw `transfer` calldata prefix `0xa9059cbb...`.

### Test 2: Rayls Mainnet, Enygma Public Testnet Pilot, and Sovereign Contracts

We verified Rayls across three primary artifacts:

1. **Live Rayls Public Chain Mainnet (`https://mainnet-rpc.rayls.com`, Chain ID `72957`):** Client `1.5.3 (6611b476...)` at block `17,232,372` (`2026-12-26T07:33:06Z`, [Rayls Mainnet Explorer](https://explorer.rayls.com/)), with a 20-block average cadence of `1.3 s`. The live TokenOne vault at `0x870c2c4cfAf895f55163385813164E5808AE7029` returned `11,565` bytes of deployed bytecode.
2. **Live Enygma Public Testnet Pilot (`https://testnet-rpc.rayls.com`, Chain ID `7295799`):** Explicitly a **testnet pilot** using test tokens (not mainnet). Client `1.6.0 (5e145669...)` at block `30,337,326`, with `EnygmaRelay` live at `0x57029f958917c80db8cce0ab02d380fe9778b6c3` (`7,926` bytes). Inspecting live shielded `relay` transaction [`0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087`](https://testnet-explorer.rayls.com/tx/0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087) (block `30,237,439`, Dec 25, 2026) shows **zero plaintext transfer amounts or counterparties** to an outside observer: the 14 emitted logs expose only `PriceUsed`, `Nullifier`, `Commitment`, and `EncryptedNote` ciphertext.
3. **Apache-2.0 Sovereign Contracts (`raylsnetwork/rayls-sovereign-contracts`, commit `ed886388`):** Direct inspection confirmed `ParticipantStorageV1.sol` (participant chain IDs, roles, and governance status), `EnygmaManagerV1.sol`, `EnygmaTokenManagerV1.sol`, `RaylsAccessManagerV1.sol`, and `DvpSettlement.sol`. Together with encrypted auditor view keys, cross-chain records remain **shielded from the public, not from the auditor**.

### Test 3: ZKsync Prividium Core RPC Gate Inspection

Inspecting [matter-labs/prividium-core](https://github.com/matter-labs/prividium-core) at commit `4f1347d8` (Nov 12, 2026) verified two concrete facts:

- **RPC read gating:** `packages/access-control/src/user-access-control.ts` explicitly gates four read methods behind zone/role permissions: `eth_getBlockByNumber`, `eth_getLogs`, `eth_getTransactionByHash`, and `eth_getTransactionReceipt`. An uninvolved peer without role permission is blocked at the proxy rather than reading plaintext logs as on plain Besu.
- **Commercial vs. open-source boundary:** `NOTICE` and `README.md` confirm the Apache-2.0 license covers only the core proxy and permissions API, while the admin UI, user portal, and managed operations are commercial components. The sequencer and zone administrator still hold full ledger state.

### Test 4: Canton Open Source 3.8.1 (Non-EVM Sub-Transaction Privacy Benchmark)

To benchmark Path 3 directly against plain Besu, we ran a local 3-participant Canton Open Source `3.8.1` topology (`BankA`, `BankB`, `CompetitorC`) on a single BFT synchronizer at `2026-12-26T07:40:11Z`:

- Bank A issued **10 bilateral USD IOUs** to Bank B (median submit-to-commit latency `944.1 ms`, min `758.4 ms`, max `1,998.4 ms`; visible at Bank B median `959.3 ms`).
- **Visibility result:** Bank A saw `10/10` IOUs, Bank B saw `10/10` IOUs, and Competitor Bank C saw **`0/10`** in both its party Active Contract Set (`0`) and its node-operator ACS (`0`).
- **Positive control:** After creating a separate control contract (`00e41f87...`) involving Competitor C, Competitor C's ACS showed `1` contract (the control) and still `0/10` of the private Bank A to Bank B IOUs.

## How a bank decision committee should choose

No single alternative fits every institution. A practical shortlist follows four decision rules:

1. **Need multi-bank EVM privacy, real-time regulatory auditability, and an optional path to public liquidity?** Choose **Rayls Private Networks** (keep Besu at the Hub, isolate each bank on a Sovereign EVM, and keep records shielded from the public, not from the auditor).
2. **Already running Besu and want modular open-source privacy domains (or cross-chain liquidity without changing consensus)?** Evaluate **Kaleido + Paladin v1.0.0** for pluggable privacy domains, or **Polygon CDK Besu** if the primary goal is connecting a private Besu chain to Agglayer liquidity.
3. **Want an institutional ZK rollup with role-gated RPC access control under a single operator/zone model?** Evaluate **ZKsync Prividium**, factoring in the commercial licensing of its admin UI and managed operations.
4. **Willing to leave Solidity and ERC-20 tooling for native sub-transaction or channel-based privacy?** Evaluate **Canton Network** (strongest capital-markets traction in Daml), **Hyperledger Fabric** (channel/PDC enterprise governance), or **R3 Corda** (point-to-point UTXO settlement). For compliant access to public Ethereum L1, look at **Nethermind**; for permissioned EVM L1s, look at **Avalanche Evergreen L1s**. Rule out **GoQuorum** for any new build.

## Honest scope and limitations

A compliance review should know exactly what these tests prove and what they do not:

- **Single-host local benchmarks:** Both the Hyperledger Besu `26.11.3` QBFT run (1 validator, loopback `127.0.0.1:18545`) and the Canton `3.8.1` run (3 in-memory participants on 1 host) verify **visibility rules and RPC semantics**, not multi-region production throughput or WAN consensus latency.
- **Rayls verification boundary:** Running a full multi-bank Rayls Private Network Hub and Sovereign node stack requires a Docker/Kubernetes operator environment not available on this containerless host. We therefore verified Rayls through three primary artifacts: live Mainnet `72957` RPC, live **Enygma Public testnet pilot** `7295799` shielded transaction inspection (test tokens only, not mainnet), and direct inspection of the Apache-2.0 `rayls-sovereign-contracts` repository.
- **Prividium Core boundary:** Standing up a live Prividium Core proxy requires PostgreSQL and a ZKsync sequencer; we verified its exact Permix RPC read-gating code and license scope directly from `matter-labs/prividium-core` commit `4f1347d8`.

## Reproducibility and Sources

Every script, raw JSON output, and SHA-256 checksum from this verification is available in the public repository: [github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives](https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives).

### Primary Sources
- [Hyperledger Besu v25.6.0 Release (June 4, 2025)](https://github.com/besu-eth/besu/releases/tag/25.6.0)
- [Sunsetting Tessera and Simplifying Hyperledger Besu - LF Decentralized Trust (Sep 24, 2024)](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu)
- [Rayls Private Networks Documentation](https://docs.rayls.com/docs/rayls-private-networks?utm_content=cryptobunny)
- [Rayls Private Network Hub](https://docs.rayls.com/docs/private-network-hub?utm_content=cryptobunny)
- [Rayls Private Network Technical Architecture](https://docs.rayls.com/docs/private-network-architecture?utm_content=cryptobunny)
- [How Enygma Works](https://docs.rayls.com/docs/how-enygma-works?utm_content=cryptobunny)
- [Rayls Auditing Documentation](https://docs.rayls.com/docs/auditing?utm_content=cryptobunny)
- [Enygma Public (Testnet Pilot) Documentation](https://docs.rayls.com/docs/enygma-public?utm_content=cryptobunny)
- [Rayls Public Chain Reference](https://docs.rayls.com/docs/public-chain-reference?utm_content=cryptobunny)
- [Núclea Case Study](https://www.rayls.com/case-studies/nuclea?utm_content=cryptobunny)
- [Núclea + Rayls AMA Recap (Dec 11, 2025)](https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_content=cryptobunny)
- [Rayls Sovereign Contracts (GitHub, Apache-2.0)](https://github.com/raylsnetwork/rayls-sovereign-contracts)
- [Rayls Mainnet Explorer](https://explorer.rayls.com/)
- [Rayls Testnet Explorer - Enygma Public Pilot Tx 0x4dee8147...](https://testnet-explorer.rayls.com/tx/0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087)
- [Kaleido Paladin Overview](https://www.kaleido.io/paladin)
- [LFDT Paladin GitHub Releases (v1.0.0 June 25, 2026)](https://github.com/LFDT-Paladin/paladin/releases)
- [Polygon CDK Besu Announcement (Oct 19, 2026)](https://polygon.technology/blog/introducing-cdk-besu)
- [ZKsync Prividium Unified Stack (Dec 8, 2026)](https://prividium.com/newsroom/prividium-one-stack-institutional-finance)
- [Prividium Core GitHub Repository](https://github.com/matter-labs/prividium-core)
- [Nethermind + UBS Ethereum Compliance PoC (Sep 21, 2026)](https://www.nethermind.io/blog/compliance-on-ethereum-ubs)
- [Avalanche Evergreen L1s](https://evergreen.avax.network/) and [Avalanche L1s Docs](https://build.avax.network/docs/avalanche-l1s)
- [GoQuorum Archived Repository (Consensys)](https://github.com/Consensys/quorum)
- [DTCC and Digital Asset on Canton Network (Dec 17, 2025)](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network)
- [Eurosystem Project Pontes Launch - ECB (Sep 21, 2026)](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html)
- [R3 Corda Project Helvetia Phase III](https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement)
