// Characterize all original LMS contracts over real HTTP without real payments.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { execFileSync } = require('node:child_process');
const { once } = require('node:events');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const project = path.join(root, 'ecommerce-api-legacy');
const baseline = process.argv.includes('--baseline');
const base = '6d1ce6248c3e956801010a89d8bdaab48029bf30';
process.env.NODE_PATH = path.join(project, 'node_modules');
require('node:module').Module._initPaths();
const express = require(path.join(project, 'node_modules/express'));
const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'mvc-node-'));
const token = require('node:crypto').randomBytes(32).toString('hex');
let server, database, manager;
const originalLog = console.log;
// Legacy checkout prints sensitive fields. Never include that output in artifacts.
console.log = () => {};
(async () => {
  let app;
  if (baseline) {
    const files = ['src/AppManager.js', 'src/utils.js'];
    for (const file of files) {
      const target = path.join(temporary, file);
      fs.mkdirSync(path.dirname(target), { recursive: true });
      fs.writeFileSync(target, execFileSync('git', ['show', `${base}:ecommerce-api-legacy/${file}`], { cwd: root }));
    }
    const AppManager = require(path.join(temporary, 'src/AppManager.js'));
    app = express();
    app.use(express.json());
    manager = new AppManager();
    manager.initDb();
    manager.setupRoutes(app);
    await new Promise((resolve, reject) => manager.db.get('SELECT 1', error => error ? reject(error) : resolve()));
    await new Promise((resolve, reject) => manager.db.run('INSERT INTO users(name,email,pass) VALUES (?,?,?)', ['Unused', 'unused@example.test', 'synthetic'], error => error ? reject(error) : resolve()));
  } else {
    const { createApp } = require(path.join(project, 'src/app.js'));
    app = await createApp({ adminToken: token, seed: true, seedPassword: 'synthetic-seed', logger: { info() {} } });
    database = app.locals.database;
    await database.transaction(sql => sql.run('INSERT INTO users(name,email,pass) VALUES (?,?,?)', ['Unused', 'unused@example.test', 'synthetic-unused']));
  }
  server = app.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = `http://127.0.0.1:${server.address().port}`;
  const records = [];
  async function request(method, route, body, status = 200, record = true) {
    const response = await fetch(address + route, { method, headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }, body: body ? JSON.stringify(body) : undefined });
    const raw = await response.text();
    assert.equal(response.status, status, `${method} ${route}: ${raw}`);
    let data;
    try { data = JSON.parse(raw); } catch { data = raw; }
    if (Array.isArray(data)) {
      data.sort((a,b) => a.course.localeCompare(b.course));
      for (const course of data) course.students.sort((a,b) => a.student.localeCompare(b.student));
    }
    if (record) records.push({ method, path: route, status, response: data });
    return data;
  }
  const checkout = { usr: 'Test Buyer', eml: 'buyer@example.test', pwd: 'synthetic-buyer', c_id: 1, card: '4111111111111111' };
  const created = await request('POST', '/api/checkout', checkout);
  assert.equal(typeof created.enrollment_id, 'number');
  await request('POST', '/api/checkout', { ...checkout, card: '5111111111111111' }, 400);
  await request('POST', '/api/checkout', { ...checkout, c_id: 999999 }, 404);
  await request('GET', '/api/admin/financial-report');
  await request('DELETE', '/api/users/2', undefined, 200, false); // Success text intentionally corrected.
  if (baseline) {
    const count = await new Promise((resolve, reject) => manager.db.get('SELECT COUNT(*) AS total FROM users WHERE id=2', (error,row) => error ? reject(error) : resolve(row.total)));
    assert.equal(count, 0);
  } else {
    assert.equal((await database.read(sql => sql.get('SELECT COUNT(*) AS total FROM users WHERE id=2'))).total, 0);
  }
  const evidence = path.join(root, 'reports/evidence');
  const mode = baseline ? 'baseline' : 'refactored';
  if (!baseline) assert.deepEqual(records, JSON.parse(fs.readFileSync(path.join(evidence, 'baseline-project-2.json'), 'utf8')).requests);
  fs.writeFileSync(path.join(evidence, `${mode}-project-2.json`), JSON.stringify({ project: 'ecommerce-api-legacy', mode, boot: 'real HTTP on loopback', contracts: 3, requests: records }, null, 2) + '\n');
  originalLog(`PASS ecommerce-api-legacy: 3 contracts over real HTTP; ${records.length} characterized responses; deletion DB effect verified; mode=${mode}`);
})().catch(error => { console.error(error); process.exitCode = 1; }).finally(async () => {
  console.log = originalLog;
  if (server) await new Promise(resolve => server.close(resolve));
  if (manager) await new Promise(resolve => manager.db.close(resolve));
  if (database) await database.close();
  // Only the directory returned by mkdtemp, under the explicitly intended OS temp root.
  assert.equal(path.dirname(path.resolve(temporary)), path.resolve(os.tmpdir()));
  assert.ok(path.basename(temporary).startsWith('mvc-node-'));
  fs.rmSync(temporary, { recursive: true });
});
