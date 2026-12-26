#!/usr/bin/env node
/**
 * Test 1: Local Hyperledger Besu 26.11.3 QBFT Baseline ("Plain Besu after v25.6.0")
 * - Boots a local single-validator QBFT Besu 26.11.3 node on 127.0.0.1:18545 (isolated temp dir)
 * - Verifies web3_clientVersion, qbft_getValidatorsByBlockNumber
 * - Verifies removed Tessera privacy RPCs (eea_sendRawTransaction, priv_getPrivacyPrecompileAddress) return -32601
 * - Compiles & deploys BankUSD (minimal ERC-20 tokenized deposit contract)
 * - Mints 5,000,000 BankUSD to Bank A, settles 1,000,000 BankUSD from Bank A -> Bank B
 * - Queries the node as uninvolved Competitor Bank C: proves Bank C sees plaintext Transfer(BankA, BankB, 1,000,000),
 *   exact calldata, and both banks' balances!
 */
const { spawn, execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const os = require("os");
const { ethers } = require("/workspace/rayls-w8-besu-alternatives/tools/node_modules/ethers");
const solc = require("/workspace/rayls-w8-besu-alternatives/tools/node_modules/solc");

const FEAS = "/workspace/rayls-w6-feasibility";
const BESU = path.join(FEAS, "besu-26.11.3/bin/besu");
const JAVA_HOME = path.join(FEAS, "j25/jdk-25.0.5.1+2");
const PORT = 18545;
const RPC_URL = `http://127.0.0.1:${PORT}`;

const BANK_USD_SOL = `// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
contract BankUSD {
    string public name = "BankUSD Tokenized Deposit";
    string public symbol = "bUSD";
    uint8 public decimals = 6;
    address public issuer;
    mapping(address => uint256) public balanceOf;
    event Transfer(address indexed from, address indexed to, uint256 value);
    constructor() { issuer = msg.sender; }
    function mint(address to, uint256 amt) external {
        require(msg.sender == issuer, "only issuer");
        balanceOf[to] += amt;
        emit Transfer(address(0), to, amt);
    }
    function transfer(address to, uint256 amt) external returns (bool) {
        require(balanceOf[msg.sender] >= amt, "insufficient");
        balanceOf[msg.sender] -= amt;
        balanceOf[to] += amt;
        emit Transfer(msg.sender, to, amt);
        return true;
    }
}
`;

async function rpc(method, params = []) {
  const res = await fetch(RPC_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
  });
  return res.json();
}

async function waitForRpc(timeoutMs = 30000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await rpc("web3_clientVersion");
      if (r && r.result) return r.result;
    } catch {}
    await new Promise((r) => setTimeout(r, 400));
  }
  throw new Error("Timed out waiting for Besu RPC");
}

async function main() {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "besu-w8-"));
  const dataDir = path.join(tmpDir, "data");
  const netDir = path.join(tmpDir, "net");
  fs.mkdirSync(dataDir, { recursive: true });

  // Deterministic throwaway test wallets (local loopback chain only, zero real value)
  const issuer = new ethers.Wallet(ethers.id("w8-besu-issuer-throwaway"));
  const bankA = new ethers.Wallet(ethers.id("w8-besu-bankA-throwaway"));
  const bankB = new ethers.Wallet(ethers.id("w8-besu-bankB-throwaway"));
  const competitorC = new ethers.Wallet(ethers.id("w8-besu-competitorC-throwaway"));

  // Generate 1-validator QBFT network config using besu operator
  const cfgPath = path.join(tmpDir, "qbftConfig.json");
  fs.writeFileSync(cfgPath, JSON.stringify({
    genesis: {
      config: {
        chainId: 13372026,
        shanghaiTime: 0,
        zeroBaseFee: true,
        qbft: { blockperiodseconds: 1, epochlength: 30000, requesttimeoutseconds: 4 }
      },
      nonce: "0x0",
      timestamp: "0x0",
      gasLimit: "0x1fffffffffffff",
      difficulty: "0x1",
      mixHash: "0x63746963616c2062797a616e74696e65206661756c7420746f6c6572616e6365",
      alloc: {
        [issuer.address]: { balance: "0x1000000000000000000000" },
        [bankA.address]: { balance: "0x1000000000000000000000" },
        [bankB.address]: { balance: "0x1000000000000000000000" },
        [competitorC.address]: { balance: "0x1000000000000000000000" }
      }
    },
    blockchain: { nodes: { generate: true, count: 1 } }
  }, null, 2));

  execFileSync(BESU, [
    "operator", "generate-blockchain-config",
    `--config-file=${cfgPath}`,
    `--to=${netDir}`,
    "--private-key-file-name=key"
  ], { env: { ...process.env, JAVA_HOME }, stdio: "pipe" });

  const keysDir = path.join(netDir, "keys");
  const nodeAddr = fs.readdirSync(keysDir)[0];
  fs.copyFileSync(path.join(keysDir, nodeAddr, "key"), path.join(dataDir, "key"));
  fs.copyFileSync(path.join(keysDir, nodeAddr, "key.pub"), path.join(dataDir, "key.pub"));
  const genesisPath = path.join(netDir, "genesis.json");

  // Compile BankUSD.sol
  const solInput = {
    language: "Solidity",
    sources: { "BankUSD.sol": { content: BANK_USD_SOL } },
    settings: { outputSelection: { "*": { "*": ["abi", "evm.bytecode.object"] } } }
  };
  const compiled = JSON.parse(solc.compile(JSON.stringify(solInput)));
  const contractObj = compiled.contracts["BankUSD.sol"]["BankUSD"];
  const abi = contractObj.abi;
  const bytecode = "0x" + contractObj.evm.bytecode.object;

  // Boot Besu 26.11.3
  const logStream = fs.createWriteStream(path.join(tmpDir, "besu.log"));
  const proc = spawn(BESU, [
    `--data-path=${dataDir}`,
    `--genesis-file=${genesisPath}`,
    "--rpc-http-enabled",
    "--rpc-http-host=127.0.0.1",
    `--rpc-http-port=${PORT}`,
    "--rpc-http-api=ETH,NET,WEB3,QBFT,ADMIN",
    "--host-allowlist=*",
    "--min-gas-price=0",
    "--discovery-enabled=false", "--p2p-port=30399"
  ], { env: { ...process.env, JAVA_HOME } });
  proc.stdout.pipe(logStream);
  proc.stderr.pipe(logStream);

  try {
    const clientVersion = await waitForRpc(40000);
    const validators = (await rpc("qbft_getValidatorsByBlockNumber", ["latest"])).result;
    const eeaProbe = await rpc("eea_sendRawTransaction", ["0x"]);
    const privProbe = await rpc("priv_getPrivacyPrecompileAddress", []);

    const provider = new ethers.JsonRpcProvider(RPC_URL);
    const issuerSigner = issuer.connect(provider);
    const bankASigner = bankA.connect(provider);

    // Deploy BankUSD
    const factory = new ethers.ContractFactory(abi, bytecode, issuerSigner);
    const t0 = Date.now();
    const token = await factory.deploy({ gasPrice: 0 });
    const deployReceipt = await token.deploymentTransaction().wait();
    const deployMs = Date.now() - t0;
    const tokenAddr = await token.getAddress();

    // Mint 5,000,000 bUSD to Bank A
    const mintTx = await token.mint(bankA.address, 5_000_000_000_000n, { gasPrice: 0 });
    const mintReceipt = await mintTx.wait();

    // Bank A settles 1,000,000 bUSD to Bank B
    const tokenAsBankA = token.connect(bankASigner);
    const t1 = Date.now();
    const settleTx = await tokenAsBankA.transfer(bankB.address, 1_000_000_000_000n, { gasPrice: 0 });
    const settleReceipt = await settleTx.wait();
    const settleMs = Date.now() - t1;

    // Now Competitor Bank C (completely uninvolved third party on the same Besu node) reads everything!
    const compProvider = new ethers.JsonRpcProvider(RPC_URL);
    const compToken = new ethers.Contract(tokenAddr, abi, compProvider);
    const seenLogs = await compProvider.getLogs({ address: tokenAddr, fromBlock: 0, toBlock: "latest" });
    const iface = new ethers.Interface(abi);
    const decodedLogs = seenLogs.map((l) => {
      const p = iface.parseLog(l);
      return {
        blockNumber: l.blockNumber,
        txHash: l.transactionHash,
        event: p.name,
        from: p.args[0],
        to: p.args[1],
        value_raw: p.args[2].toString(),
        value_bUSD: Number(p.args[2]) / 1e6
      };
    });
    const compSeesBankABalance = Number(await compToken.balanceOf(bankA.address)) / 1e6;
    const compSeesBankBBalance = Number(await compToken.balanceOf(bankB.address)) / 1e6;
    const compSeesRawTx = await compProvider.getTransaction(settleReceipt.hash);

    const out = {
      timestamp_utc: new Date().toISOString(),
      environment: "Local Hyperledger Besu 26.11.3 QBFT (1 validator, loopback 127.0.0.1:18545, chainId 13372026)",
      client_version: clientVersion,
      qbft_validators: validators,
      removed_tessera_privacy_rpcs: {
        eea_sendRawTransaction: eeaProbe.error,
        priv_getPrivacyPrecompileAddress: privProbe.error
      },
      actors: {
        issuer: issuer.address,
        bankA: bankA.address,
        bankB: bankB.address,
        competitorC: competitorC.address
      },
      contract: {
        name: "BankUSD",
        address: tokenAddr,
        deploy_tx: deployReceipt.hash,
        deploy_block: deployReceipt.blockNumber,
        deploy_ms: deployMs
      },
      settlement_bankA_to_bankB: {
        amount_bUSD: 1000000,
        tx_hash: settleReceipt.hash,
        block_number: settleReceipt.blockNumber,
        status: settleReceipt.status,
        gas_used: settleReceipt.gasUsed.toString(),
        settlement_ms: settleMs
      },
      competitorC_read_test: {
        can_read_transfer_event_plaintext: decodedLogs.some(l => l.from === bankA.address && l.to === bankB.address && l.value_bUSD === 1000000),
        can_read_bankA_balance: compSeesBankABalance,
        can_read_bankB_balance: compSeesBankBBalance,
        can_read_raw_calldata_prefix: compSeesRawTx.data.slice(0, 74),
        decoded_events_seen_by_competitorC: decodedLogs
      }
    };

    const outPath = "/workspace/rayls-w8-besu-alternatives/evidence/test1_besu_plain_qbft.json";
    fs.writeFileSync(outPath, JSON.stringify(out, null, 2));
    console.log(JSON.stringify(out, null, 2));
  } finally {
    proc.kill("SIGTERM");
    await new Promise((r) => setTimeout(r, 1500));
    try { proc.kill("SIGKILL"); } catch {}
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
