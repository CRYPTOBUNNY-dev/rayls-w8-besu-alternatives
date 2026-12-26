# What are the alternatives to Hyperledger Besu for banks? I tested 5 stacks

No single alternative replaces Hyperledger Besu for every bank. After [Hyperledger Besu v25.6.0](https://github.com/besu-eth/besu/releases/tag/25.6.0) removed Tessera private transactions and onchain permissioning, banks face three practical paths: keep Besu or EVM and layer institutional privacy on top ([Rayls Private Networks](https://docs.rayls.com/docs/rayls-private-networks?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny), [ZKsync Prividium](https://prividium.com/newsroom/prividium-one-stack-institutional-finance), [Kaleido Paladin](https://www.kaleido.io/paladin), [Polygon CDK Besu](https://polygon.technology/blog/introducing-cdk-besu)), swap the EVM client ([Nethermind](https://www.nethermind.io/blog/compliance-on-ethereum-ubs) or [Avalanche Evergreen L1s](https://evergreen.avax.network/), skipping archived [Consensys GoQuorum](https://github.com/Consensys/quorum)), or leave EVM for native sub-transaction privacy ([Canton Network](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network), Hyperledger Fabric, R3 Corda).

![What are the alternatives to Hyperledger Besu for banks? Three institutional paths after Besu v25.6.0, 51 of 51 checks passed across 4 local runtime tests and 1 public network check](assets/cover.png)

*I wrote this for The Rail, the Rayls community program, where members earn points for their work.*

On December 26, 2026, I ran five hands-on tests (`verify.py`, [GitHub repo](https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives)) (four local runtime tests and one public network check) to answer the one question every bank compliance officer asks first: when Bank A settles $1,000,000 to Bank B, what can Competitor C read? Locally, I tested Hyperledger Besu 26.11.3 QBFT, a 3-bank Rayls Private Network stack (Bank A, Bank B, Competitor C, Besu Hub, and Auditor API), ZKsync Prividium Core Permix HTTP JSON-RPC gating (`65/65` Vitest + local `HTTP 200`/`403` proxy calls), and a 3-bank Canton 3.8.1 BFT network. On public networks, I queried live Rayls Mainnet (chain `72957`), the Enygma Public testnet pilot (chain `7295799`), and the Apache-2.0 Sovereign contracts repo. All 51 checks pass offline from 13 SHA-256 hashed scripts and raw evidence files by running `verify.py` and `sha256sum`.

## Which alternative fits your bank? (Quick picker)

| Bank requirement | Best-fit path | Primary alternative(s) | Key tradeoff |
| :--- | :--- | :--- | :--- |
| Keep Solidity/EVM, isolate competitor ledgers, and keep a built-in regulator/auditor view | Path 1: Layer privacy over Besu / EVM | **Rayls Private Networks** (or Kaleido Paladin v1.0.0) | Operates per-bank Sovereign chains + Hub; Enygma Public is a testnet pilot |
| Keep EVM + Ethereum ZK validity proofs with role-gated RPC access | Path 1: Layer privacy over EVM | **ZKsync Prividium** (or Polygon CDK Besu) | Proxy operator sees plaintext before gating; commercial admin UI sits outside Apache-2.0 Core |
| Swap the EVM execution client without changing Solidity tooling | Path 2: Swap EVM client | **Nethermind** or **Avalanche Evergreen L1s** (skip archived GoQuorum) | Neither adds native sub-transaction privacy by itself; pair with an external privacy layer |
| Require cryptographic sub-transaction privacy on a shared ledger and can leave EVM | Path 3: Leave EVM | **Canton Network** (Daml), Hyperledger Fabric, or R3 Corda | Non-EVM smart contract stack (Daml/Go/Java); synchronizer still observes encrypted traffic metadata |

## Key takeaways

- Plain Hyperledger Besu 26.11.3 no longer provides transaction privacy: `eea_sendRawTransaction` and `priv_getPrivacyPrecompileAddress` both return JSON-RPC `-32601 Method not found`, and Competitor C decoded a 1,000,000 bUSD `BankUSD` transfer plus both bank balances in plaintext.
- In my local 3-bank **Rayls Private Network** run (Bank A `12345`, Bank B `12346`, Competitor C `12347`, Hub `1337`), Bank A settled `1,000,000 BUSD` privately to Bank B (`5,000,000` supply conserved at mirror `0x4878638d...`). Competitor C saw `0` hits across `195` scanned transactions, the Hub carried `0` plaintext recipient or amount hits across `9` transactions, and the Auditor API indexed `4` participants and `2` cross-bank settlement records (shielded from the public, not from the auditor) ([Rayls Private Networks](https://docs.rayls.com/docs/rayls-private-networks?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny), [Rayls Auditing](https://docs.rayls.com/docs/auditing?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)).
- Live Rayls Mainnet ran at `1.3 s` average block time (block `17,232,372`). On the **Enygma Public** testnet pilot (chain `7295799`), a live shielded `relay` transaction emitted only `Nullifier`, `Commitment`, and `EncryptedNote` ciphertext with zero plaintext ERC-20 `Transfer` logs. Enygma Public is a testnet pilot.
- **ZKsync Prividium Core** (`4f1347d8`) passed `65/65` official `@repo/access-control` Vitest tests, and in my local HTTP JSON-RPC 2.0 proxy test wired directly to `userAccessControl`, an authorized zone bank passed `4/4` gated read RPCs (`HTTP 200`) while both an org-scoped competitor and an unauthorized Competitor C were blocked `4/4` (`HTTP 403`, JSON-RPC `-32001`). Its commercial admin UI and managed operations sit outside the Apache-2.0 Core repo.
- **Canton 3.8.1** delivered strict sub-transaction privacy in my 3-bank BFT run: Competitor C saw `0/10` private Bank A to Bank B USD IOUs (median commit `944.1 ms`) while still seeing `1/1` positive control contract, at the cost of leaving EVM for Daml.

## Why are banks looking for Hyperledger Besu alternatives now?

Hyperledger Besu remains an active Ethereum execution client maintained under LF Decentralized Trust, but its enterprise privacy stack was retired. On September 24, 2024, LF Decentralized Trust announced the [sunsetting of Tessera and simplification of Hyperledger Besu](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu), and on June 4, 2025, [Besu v25.6.0](https://github.com/besu-eth/besu/releases/tag/25.6.0) removed Tessera privacy and onchain permissioning from the codebase.

That removal broke the old assumption that a single Besu consortium network could hide bilateral bank settlement from competing member nodes. Every node with RPC access to a plain Besu QBFT chain now sees every ERC-20 transfer, balance, and raw calldata payload in plaintext.

Sources: [LF Decentralized Trust](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu), [Hyperledger Besu v25.6.0 Release](https://github.com/besu-eth/besu/releases/tag/25.6.0).

## What happened when I tested plain Besu, Rayls Private Network, Prividium Core, and Canton side by side?

Instead of comparing marketing brochures, I ran four local runtime tests and one public network check on December 26, 2026 and committed the raw JSON outputs and scripts to [CRYPTOBUNNY-dev/rayls-w8-besu-alternatives](https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives).

![Who Can Read What? 4 local runtime tests and 1 public network check for bank privacy and auditing across Besu, Rayls Private Network, Prividium Core, and Canton](assets/who_can_read_matrix.png)

![Architecture flow comparing Bank A to Bank B settlement, Competitor C peer visibility, and Auditor or Operator boundaries across Plain Besu 26.11.3, Rayls Private Network plus Enygma Pilot, ZKsync Prividium Core, and Canton 3.8.1](assets/architecture_flow.png)

### Test 1: Plain Hyperledger Besu 26.11.3 (local QBFT)

I spun up a local `besu/v26.11.3/linux-x86_64/openjdk-java-25` QBFT validator (chain `13372026`), probed the legacy privacy RPCs, deployed `BankUSD` at `0xE1a321319C6f37924d5F8f0598C3aCcef697B9ED` (block `2`), minted 5,000,000 bUSD to Bank A, and settled 1,000,000 bUSD from Bank A to Bank B in tx `0x82a21a0afc0c6da80eb75a3904b0fef718bff5b1b3ead4cc8384343df23c0714` (block `10`, `52,350` gas).

Both `eea_sendRawTransaction` and `priv_getPrivacyPrecompileAddress` returned `-32601 Method not found`. Using an uninvolved `Competitor C` address over standard RPC, I read the decoded `Transfer` event, Bank A's remaining `4,000,000 bUSD` balance, Bank B's `1,000,000 bUSD` balance, and the raw calldata prefix `0xa9059cbb...`. Plain Besu still settles fast, but it offers zero bilateral privacy against peer nodes.

### Test 2: Rayls Mainnet (72957), Enygma Public testnet pilot (7295799), and Sovereign contracts

On live [Rayls Public Chain](https://docs.rayls.com/docs/public-chain-reference?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny) mainnet (chain `72957`, [Rayls Mainnet Explorer](https://explorer.rayls.com/)), client `1.5.3` stood at block `17,232,372` with a `1.3 s` average block time over 20 blocks, and the live TokenOne vault on Rayls at `0x870c2c4cfAf895f55163385813164E5808AE7029` returned `11,565` bytes of deployed bytecode.

On [Enygma Public](https://docs.rayls.com/docs/enygma-public?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny) (chain `7295799`, which is a testnet pilot running test tokens only), the relay contract at `0x57029f958917c80db8cce0ab02d380fe9778b6c3` held `7,926` bytes of bytecode. Inspecting live shielded `relay` transaction [`0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087`](https://testnet-explorer.rayls.com/tx/0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087) (block `30,237,439`, 14 logs) showed only `Nullifier`, `Commitment`, `EncryptedNote`, and `PriceUsed` events, with zero plaintext ERC-20 `Transfer` logs.

Finally, I inspected [raylsnetwork/rayls-sovereign-contracts](https://github.com/raylsnetwork/rayls-sovereign-contracts) at commit `ed886388` (Apache-2.0), confirming `ParticipantStorageV1.sol`, `EnygmaManagerV1.sol`, and `RaylsAccessManagerV1.sol`. In Rayls Private Networks, each bank runs its own Sovereign EVM chain connected through the [Private Network Hub](https://docs.rayls.com/docs/private-network-hub?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny): transactions are shielded from the public, not from the auditor ([Rayls Auditing](https://docs.rayls.com/docs/auditing?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)).

### Test 3: ZKsync Prividium Core (local RPC proxy gate and license boundary)

I ran the official `@repo/access-control` Vitest suite in [matter-labs/prividium-core](https://github.com/matter-labs/prividium-core) (commit `4f1347d8`), where `65/65` tests passed. I then wired a local HTTP JSON-RPC 2.0 proxy directly to `userAccessControl` (`permix`) and queried the four gated read methods (`eth_getBlockByNumber`, `eth_getLogs`, `eth_getTransactionByHash`, `eth_getTransactionReceipt`).

An authorized zone bank received `HTTP 200` on `4/4` calls, while both an org-scoped competitor and an unauthorized Competitor C received `HTTP 403` (JSON-RPC `-32001`) on `4/4` calls, plus `403` on an unauthorized `eth_chainId` negative control. The trust boundary is important for compliance teams: the Prividium proxy operator still sees plaintext before gating, and its commercial admin UI, user web app, and managed tooling sit outside the Apache-2.0 Core repository.

### Test 4: Canton 3.8.1 (local 3-bank BFT sub-transaction privacy)

I booted a local 3-bank Canton 3.8.1 BFT ledger (`BankA`, `BankB`, `CompetitorC`) and created 10 bilateral USD IOU contracts between Bank A and Bank B. Both Bank A and Bank B saw `13/13` contracts, with `944.1 ms` median submit-to-commit latency (`959.3 ms` visible at Bank B).

`Competitor C` saw `0/10` contracts at both the party ACS and node-operator ACS levels. To prove Competitor C's node was healthy and connected, I then created one positive control contract involving Competitor C: it immediately saw `1/1` of its own control contract while still seeing `0/10` of Bank A and Bank B's private IOUs. The tradeoff is leaving Solidity/EVM for Daml, and while payload contents stay encrypted, the Canton synchronizer still observes encrypted traffic metadata.

### Test 5: Rayls Private Network (local 3-bank stack and Auditor API)

I deployed a local 3-bank Rayls Private Network (`rayls-sovereign-cli`, commit `c356f92`) with Bank A (`chainId 12345`), Bank B (`12346`), Competitor C (`12347`), the Private Network Hub (`1337`), and the Governance/Auditor API (`:9100`). Bank A deployed `BUSD` (`0xaB7B4c595d3cE8C85e16DA86630f2fc223B05057`) and settled `1,000,000 BUSD` privately to Bank B (mirror `0x4878638dF091A638e0dF0E5D59E73F639f76499C`, conserving `4,000,000 + 1,000,000 = 5,000,000` supply).

Scanning `195` transactions on Competitor C's node returned `0` hits for Bank B's address or amount, and scanning `9` Hub transactions returned `0` plaintext recipient or amount hits. Meanwhile, the authenticated Auditor API indexed all `4` participants and `2` cross-bank settlement records (returning `HTTP 401` without auth). A `25,000 BUSD` positive control settlement from Bank A to Competitor C conserved total 3-bank supply (`3,975,000 + 1,000,000 + 25,000 = 5,000,000`) while Competitor C remained blind (`0` hits) to Bank B's `1,000,000 BUSD` settlement. For banks settling real cash legs, onchain privacy still pairs with each bank's offchain settlement or RTGS rail.

![Real terminal output of python3 verify.py passing 51 of 51 assertions across 4 local runtime tests and 1 public network check](assets/terminal-pass.png)

![Real terminal proof digest and 13 of 13 SHA-256 verification](assets/terminal-proof-hashes.png)

## Which of the 9 Besu alternatives fits your bank's architecture?

Banks do not pick a Besu replacement in a vacuum. The right choice depends on whether the institution wants to keep Solidity and existing Besu ops, swap the EVM client, or leave EVM altogether.

![9 Alternatives to Hyperledger Besu for Banks grouped by three institutional paths](assets/alternatives_comparison.png)

### Path 1: Keep Besu or EVM and layer institutional privacy

- **Rayls Private Networks:** Each bank runs a Sovereign EVM chain linked by a Besu-based [Private Network Hub](https://docs.rayls.com/docs/private-network-hub?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny), using [Enygma](https://docs.rayls.com/docs/how-enygma-works?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny) account-based Pedersen commitments, zero-knowledge proofs, ML-KEM post-quantum shared secrets, and nullifiers on the Hub for confidential cross-bank settlement (while each bank's Sovereign chain keeps ordinary ERC-20 balances) with a built-in auditor view (shielded from the public, not from the auditor). [Núclea](https://www.rayls.com/case-studies/nuclea?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny) runs close to R$1B in tokenized receivables on a Rayls Private Network ([December 11, 2025 Núclea AMA recap](https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)), and Rayls Public Chain gives an optional bridge to public EVM liquidity. Enygma Public is a testnet pilot.
- **ZKsync Prividium:** Runs a private ZKsync validium anchored to Ethereum with role-gated RPC reads via [matter-labs/prividium-core](https://github.com/matter-labs/prividium-core) and commercial bank tooling from Matter Labs ([ZKsync Prividium institutional stack](https://prividium.com/newsroom/prividium-one-stack-institutional-finance)). Strong fit for a single bank or consortium anchored directly to Ethereum L1.
- **Kaleido + LFDT Paladin:** [Kaleido Paladin](https://www.kaleido.io/paladin) (Apache-2.0 [LFDT-Paladin/paladin](https://github.com/LFDT-Paladin/paladin/releases), v1.0.0 released June 25, 2026) adds programmable privacy domains (Zeto ZK, Noto, Pente) directly over Besu nodes. Best fit for teams already running Kaleido managed Besu clusters.
- **Polygon CDK Besu:** [Polygon CDK Besu](https://polygon.technology/blog/introducing-cdk-besu) pairs a permissioned Besu execution client with ZK validity proofs and Agglayer interoperability for institutions targeting Polygon's cross-chain liquidity.

### Path 2: Swap the EVM client (skip archived GoQuorum)

- **Nethermind:** High-performance .NET Ethereum client used in [two Ethereum compliance PoCs with UBS](https://www.nethermind.io/blog/compliance-on-ethereum-ubs). Good if the goal is replacing the Besu JVM runtime, though banks still need a separate privacy layer.
- **Avalanche Evergreen L1s:** [Avalanche Evergreen L1s](https://evergreen.avax.network/) ([Avalanche L1s documentation](https://build.avax.network/docs/avalanche-l1s)) provide permissioned validator sets and gas/transaction allowlists, though ledger state remains visible to subnet participants.
- **Avoid Consensys GoQuorum:** Consensys [officially archived Consensys/quorum](https://github.com/Consensys/quorum). It is no longer a viable production migration target for banks.

### Path 3: Leave EVM for native sub-transaction privacy

- **Canton Network:** Purpose-built for multi-bank privacy using Daml smart contracts, backed by production adoption including [DTCC and Digital Asset](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network) tokenizing DTC-custodied US Treasuries. Best fit when sub-transaction privacy is mandatory and leaving Solidity is acceptable.
- **Hyperledger Fabric:** Mature non-EVM enterprise ledger under LF Decentralized Trust using isolated channels and Private Data Collections (PDC), widely deployed in trade finance consortia.
- **R3 Corda:** Point-to-point JVM/Kotlin UTXO ledger proven in central bank settlement such as [SIX and Swiss National Bank's Project Helvetia Phase III](https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement) and European wholesale DLT trials alongside the ECB's [Project Pontes launch on September 21, 2026](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html).

## How to verify every check yourself

Clone the evidence repository and run the offline verifier. No private keys, mainnet gas, or paid RPC endpoints are required:

```bash
git clone https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives.git
cd rayls-w8-besu-alternatives
python3 verify.py
sha256sum -c SHA256SUMS.txt
```

All 51 assertions across all 4 local runtime tests, the public network check, and all 13 SHA-256 hashes reproduce deterministically from the committed raw JSON outputs and scripts. Own research, not financial advice.

## Sources

- [Hyperledger Besu v25.6.0 Release (June 4, 2025)](https://github.com/besu-eth/besu/releases/tag/25.6.0)
- [Sunsetting Tessera and Simplifying Hyperledger Besu - LF Decentralized Trust (Sep 24, 2024)](https://www.lfdecentralizedtrust.org/blog/sunsetting-tessera-and-simplifying-hyperledger-besu)
- [Rayls Private Networks Documentation](https://docs.rayls.com/docs/rayls-private-networks?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Rayls Private Network Hub](https://docs.rayls.com/docs/private-network-hub?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Rayls Private Network Technical Architecture](https://docs.rayls.com/docs/private-network-architecture?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [How Enygma Works](https://docs.rayls.com/docs/how-enygma-works?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Rayls Auditing Documentation](https://docs.rayls.com/docs/auditing?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Enygma Public (Testnet Pilot) Documentation](https://docs.rayls.com/docs/enygma-public?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Rayls Public Chain Reference](https://docs.rayls.com/docs/public-chain-reference?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Núclea Case Study](https://www.rayls.com/case-studies/nuclea?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Núclea + Rayls AMA Recap (Dec 11, 2025)](https://www.rayls.com/blog/nuclea-rayls-ama-recap?utm_source=substack&utm_medium=community&utm_campaign=the_rail&utm_content=cryptobunny)
- [Rayls Sovereign Contracts (GitHub, Apache-2.0)](https://github.com/raylsnetwork/rayls-sovereign-contracts)
- [Rayls Mainnet Explorer](https://explorer.rayls.com/)
- [Rayls Testnet Explorer - Enygma Public Pilot Tx 0x4dee8147...](https://testnet-explorer.rayls.com/tx/0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087)
- [Kaleido Paladin Overview](https://www.kaleido.io/paladin)
- [LFDT Paladin GitHub Releases (v1.0.0 June 25, 2026)](https://github.com/LFDT-Paladin/paladin/releases)
- [Polygon CDK Besu Announcement (Oct 19, 2026)](https://polygon.technology/blog/introducing-cdk-besu)
- [ZKsync Prividium Unified Stack (Dec 8, 2026)](https://prividium.com/newsroom/prividium-one-stack-institutional-finance)
- [Prividium Core GitHub Repository](https://github.com/matter-labs/prividium-core)
- [Nethermind + UBS Ethereum Compliance PoC (Sep 21, 2026)](https://www.nethermind.io/blog/compliance-on-ethereum-ubs)
- [Avalanche Evergreen L1s](https://evergreen.avax.network/)
- [Avalanche L1s Docs](https://build.avax.network/docs/avalanche-l1s)
- [GoQuorum Archived Repository (Consensys)](https://github.com/Consensys/quorum)
- [DTCC and Digital Asset on Canton Network (Dec 17, 2025)](https://www.canton.network/canton-network-press-releases/dtcc-and-digital-asset-partner-to-tokenize-dtc-custodied-us-treasury-securities-on-the-canton-network)
- [Eurosystem Project Pontes Launch - ECB (Sep 21, 2026)](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260921~e754847a7b.en.html)
- [R3 Corda Project Helvetia Phase III](https://www.r3.com/use-cases/project-helvetia-phase-iii-issuance-of-live-wholesale-cbdc-for-transaction-settlement)
- [Reproducible Evidence Repository (verify.py + SHA-256)](https://github.com/CRYPTOBUNNY-dev/rayls-w8-besu-alternatives)
