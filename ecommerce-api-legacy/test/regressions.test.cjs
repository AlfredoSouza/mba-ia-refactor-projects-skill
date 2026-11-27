const test = require('node:test');
const assert = require('node:assert/strict');
const { once } = require('node:events');
const { createApp } = require('../src/app');
const { hashPassword, verifyPassword } = require('../src/adapters/passwords');
const { financialService } = require('../src/services/financial');

const credentials = 'synthetic-admin-token';
const checkout = { usr: 'Buyer', eml: 'buyer@example.test', pwd: 'synthetic-pass', c_id: 1, card: '4111111111111111' };

async function fixture(t) {
  const logs = [];
  const app = await createApp({ adminToken: credentials, seed: true, seedPassword: 'synthetic-seed', logger: { info: entry => logs.push(entry) } });
  const server = app.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(async () => { await new Promise(resolve => server.close(resolve)); await app.locals.database.close(); });
  async function request(method, route, body, token = credentials) {
    const headers = { 'Content-Type': 'application/json' };
    if (token) headers.Authorization = 'Bearer ' + token;
    const response = await fetch(`http://127.0.0.1:${server.address().port}${route}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    const raw = await response.text();
    let data;
    try { data = JSON.parse(raw); } catch { data = raw; }
    return { status: response.status, data, raw };
  }
  return { app, database: app.locals.database, request, logs };
}

test('admin authorization, linked deletion and missing IDs', async t => {
  const { request, database } = await fixture(t);
  for (const [method, route] of [['GET', '/api/admin/financial-report'], ['DELETE', '/api/users/1']]) {
    assert.equal((await request(method, route, undefined, null)).status, 401);
    assert.equal((await request(method, route, undefined, 'wrong')).status, 401);
  }
  assert.equal((await request('DELETE', '/api/users/1')).status, 409);
  assert.equal((await request('DELETE', '/api/users/999')).status, 404);
  assert.equal((await request('DELETE', '/api/users/not-number')).status, 400);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM users'))).n, 1);
});

test('typed validation and denied payments have no writes', async t => {
  const { request, database } = await fixture(t);
  for (const body of [null, [], {}, { ...checkout, card: 4111 }, { ...checkout, c_id: true }, { ...checkout, pwd: '' }, { ...checkout, eml: 'invalid' }]) {
    assert.equal((await request('POST', '/api/checkout', body)).status, 400);
  }
  assert.equal((await request('POST', '/api/checkout', { ...checkout, card: '5111111111111111' })).status, 400);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM users'))).n, 1);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM enrollments'))).n, 1);
});

test('salted password and existing-user identity validation', async t => {
  const { request, database } = await fixture(t);
  const first = await hashPassword('same-password'), second = await hashPassword('same-password');
  assert.notEqual(first, second);
  assert.equal(await verifyPassword('same-password', first), true);
  assert.equal(await verifyPassword('wrong', first), false);
  assert.equal(await verifyPassword('same-password', 'bad-legacy-value'), false);
  assert.equal((await request('POST', '/api/checkout', checkout)).status, 200);
  assert.equal((await request('POST', '/api/checkout', { ...checkout, pwd: 'wrong' })).status, 401);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM enrollments'))).n, 2);
});

test('payment and audit failures rollback all writes; recovery succeeds', async t => {
  const { request, database } = await fixture(t);
  for (const table of ['payments', 'audit_logs']) {
    await database.transaction(sql => sql.run(`CREATE TRIGGER reject_write BEFORE INSERT ON ${table} BEGIN SELECT RAISE(ABORT, 'synthetic-sensitive-detail'); END`));
    const response = await request('POST', '/api/checkout', checkout);
    assert.equal(response.status, 500);
    assert.equal(response.raw.includes('synthetic-sensitive-detail'), false);
    for (const tableName of ['users', 'enrollments', 'payments']) {
      assert.equal((await database.read(sql => sql.get(`SELECT COUNT(*) AS n FROM ${tableName}`))).n, 1);
    }
    await database.transaction(sql => sql.run('DROP TRIGGER reject_write'));
  }
  assert.equal((await request('POST', '/api/checkout', checkout)).status, 200);
});

test('concurrent requests serialize whole transactions', async t => {
  const { request, database } = await fixture(t);
  const results = await Promise.all([request('POST', '/api/checkout', checkout), request('POST', '/api/checkout', checkout)]);
  assert.deepEqual(results.map(r => r.status), [200, 200]);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM users'))).n, 2);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM enrollments'))).n, 3);
  assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS n FROM payments'))).n, 3);
});

test('financial report uses one query independent of enrollments', async t => {
  const { database, request } = await fixture(t);
  let queries = 0;
  const measured = { read: work => database.read(sql => work({ ...sql, all: (...args) => { queries++; return sql.all(...args); } })) };
  const report = financialService(measured);
  await report();
  assert.equal(queries, 1);
  await request('POST', '/api/checkout', checkout);
  await request('POST', '/api/checkout', { ...checkout, c_id: 2 });
  queries = 0;
  const data = await report();
  assert.equal(queries, 1);
  assert.equal(data.find(c => c.course === 'Clean Architecture').revenue, 1994);
  assert.equal(data.find(c => c.course === 'Docker').revenue, 497);
});

test('logs exclude payment and password fields; DB errors are centralized', async t => {
  const { request, database, logs } = await fixture(t);
  assert.equal((await request('POST', '/api/checkout', checkout)).status, 200);
  const output = JSON.stringify(logs);
  for (const sensitive of [checkout.card, checkout.pwd, credentials, 'paymentGatewayKey']) assert.equal(output.includes(sensitive), false);
  const original = database.read;
  database.read = async () => { throw new Error('synthetic-sensitive-diagnostic'); };
  const response = await request('GET', '/api/admin/financial-report');
  assert.equal(response.status, 500);
  assert.equal(response.data, 'Erro interno');
  database.read = original;
  assert.equal((await request('GET', '/api/admin/financial-report')).status, 200);
});

test('separate apps have separate state and startup requires a credential', async t => {
  const first = await fixture(t), second = await fixture(t);
  await first.request('POST', '/api/checkout', checkout);
  assert.equal((await second.database.read(sql => sql.get('SELECT COUNT(*) AS n FROM users'))).n, 1);
  await assert.rejects(createApp({ adminToken: '', seed: false }), /ADMIN_TOKEN/);
});
