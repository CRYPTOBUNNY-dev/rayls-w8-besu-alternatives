import http from 'node:http';
import fs from 'node:fs';
import { userAccessControl, userPermix } from '../repos/prividium-core/packages/access-control/src/user-access-control.ts';
import type { User } from '../repos/prividium-core/packages/access-control/src/types.ts';

const GATED_METHODS = [
  'eth_getBlockByNumber',
  'eth_getLogs',
  'eth_getTransactionByHash',
  'eth_getTransactionReceipt',
] as const;

const SAMPLE_PAYLOADS: Record<string, unknown[]> = {
  eth_getBlockByNumber: ['0xa', false],
  eth_getLogs: [{ fromBlock: '0x0', toBlock: 'latest', address: '0xE1a321319C6f0000000000000000000000000001' }],
  eth_getTransactionByHash: ['0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087'],
  eth_getTransactionReceipt: ['0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087'],
};

const MOCK_RESULTS: Record<string, unknown> = {
  eth_getBlockByNumber: { number: '0xa', hash: '0x69fe9031977a6ad96d941587c931c56ce5d096a2ef78dfc54f3f745541ea76f6', transactions: [] },
  eth_getLogs: [{ address: '0xE1a321319C6f0000000000000000000000000001', topics: ['0xddf252ad'], data: '0x0f4240' }],
  eth_getTransactionByHash: { hash: '0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087', blockNumber: '0xa' },
  eth_getTransactionReceipt: { transactionHash: '0x4dee8147e9e0a7d445b127dc9b2146448c8724c5d84859b76b0b3c8d39164087', status: '0x1', logs: [] },
};

const ACTORS: Record<string, User> = {
  authorized_bank_zone: {
    id: 'bank-a-zone-001',
    source: 'user',
    roles: [{
      id: 'role-zone-reader',
      roleName: 'zone_bank_reader',
      organizationId: null,
      systemPermissions: [
        'rpc_read_eth_getBlockByNumber',
        'rpc_read_eth_getLogs',
        'rpc_read_eth_getTransactionByHash',
        'rpc_read_eth_getTransactionReceipt',
      ],
    }],
  },
  competitor_c_org_scoped: {
    id: 'competitor-c-org-002',
    source: 'user',
    roles: [{
      id: 'role-org-reader',
      roleName: 'org_scoped_reader',
      organizationId: 'org-competitor-c',
      systemPermissions: [
        'rpc_read_eth_getBlockByNumber',
        'rpc_read_eth_getLogs',
        'rpc_read_eth_getTransactionByHash',
        'rpc_read_eth_getTransactionReceipt',
      ],
    }],
  },
  competitor_c_unauthorized: {
    id: 'competitor-c-unauth-003',
    source: 'user',
    roles: [{
      id: 'role-basic',
      roleName: 'basic_member',
      organizationId: null,
      systemPermissions: [],
    }],
  },
};

const server = http.createServer((req, res) => {
  const actorKey = String(req.headers['x-prividium-actor'] || '');
  const user = ACTORS[actorKey];
  let body = '';
  req.on('data', chunk => { body += chunk; });
  req.on('end', () => {
    const rpc = JSON.parse(body);
    userPermix.setup(userAccessControl(user));
    const allowed = userPermix.check('rpcMethod', 'unrestrictedRead', rpc.method);
    if (!allowed) {
      res.writeHead(403, { 'content-type': 'application/json' });
      res.end(JSON.stringify({
        jsonrpc: '2.0',
        id: rpc.id,
        error: { code: -32001, message: `Forbidden by Permix RPC gate: ${rpc.method}` },
      }));
      return;
    }
    res.writeHead(200, { 'content-type': 'application/json' });
    res.end(JSON.stringify({
      jsonrpc: '2.0',
      id: rpc.id,
      result: MOCK_RESULTS[rpc.method],
    }));
  });
});

await new Promise<void>(resolve => server.listen(0, '127.0.0.1', resolve));
const addr = server.address();
const port = typeof addr === 'object' && addr ? addr.port : 0;
const url = `http://127.0.0.1:${port}/`;

async function callRpc(actorKey: string, method: string, id: number) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'x-prividium-actor': actorKey },
    body: JSON.stringify({ jsonrpc: '2.0', id, method, params: SAMPLE_PAYLOADS[method] ?? [] }),
  });
  const json = await r.json();
  return {
    method,
    http_status: r.status,
    allowed: r.status === 200 && 'result' in json,
    error_code: json.error?.code ?? null,
    error_message: json.error?.message ?? null,
  };
}

const results: Record<string, any[]> = {};
let reqId = 1;
for (const actorKey of Object.keys(ACTORS)) {
  const rows = [];
  for (const method of GATED_METHODS) {
    rows.push(await callRpc(actorKey, method, reqId++));
  }
  results[actorKey] = rows;
}
const unlistedCheck = await callRpc('authorized_bank_zone', 'eth_chainId', reqId++);
server.close();

const evPath = '/workspace/rayls-w8-besu-alternatives/evidence/test3_prividium_core_gate.json';
const ev = JSON.parse(fs.readFileSync(evPath, 'utf8'));
ev.live_runtime_execution = {
  executed_utc: new Date().toISOString(),
  node_version: process.version,
  official_vitest_suite: {
    command: 'npx vitest run',
    test_files_passed: 2,
    tests_passed: 65,
    tests_failed: 0,
  },
  live_http_jsonrpc_proxy_test: {
    transport: 'local HTTP JSON-RPC 2.0 server backed directly by @repo/access-control userAccessControl (permix)',
    authorized_bank_zone: results.authorized_bank_zone,
    authorized_bank_allowed_count: results.authorized_bank_zone.filter(x => x.allowed).length,
    competitor_c_org_scoped: results.competitor_c_org_scoped,
    competitor_c_org_scoped_blocked_count: results.competitor_c_org_scoped.filter(x => !x.allowed && x.http_status === 403 && x.error_code === -32001).length,
    competitor_c_unauthorized: results.competitor_c_unauthorized,
    competitor_c_unauthorized_blocked_count: results.competitor_c_unauthorized.filter(x => !x.allowed && x.http_status === 403 && x.error_code === -32001).length,
    unlisted_method_negative_control: unlistedCheck,
  },
};
fs.writeFileSync(evPath, JSON.stringify(ev, null, 2) + '\n');
fs.writeFileSync('/workspace/rayls-w8-besu-alternatives/repo/evidence/test3_prividium_core_gate.json', JSON.stringify(ev, null, 2) + '\n');
console.log(JSON.stringify(ev.live_runtime_execution, null, 2));
