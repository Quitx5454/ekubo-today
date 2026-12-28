const { test } = require('node:test'), assert = require('node:assert')
process.env.KV_REST_API_URL = 'http://db'; process.env.KV_REST_API_TOKEN = 't'
const sets = {}
global.fetch = async (u, o) => ({ ok: true, json: async () => JSON.parse(o.body).map(([c, k, v]) => ({ result: c === 'PFADD' ? ((sets[k] ??= new Set).add(v), 1) : c === 'PFCOUNT' ? (sets[k]?.size || 0) : 1 })) })
const handler = require('../site/api/visits.js'), Real = Date
const at = s => { global.Date = class extends Real { constructor(...a) { a.length ? super(...a) : super(s) } } }
const hit = (ip, agent = 'Mozilla', method = 'POST') => new Promise(done => { let st; handler({ method, headers: { 'x-real-ip': ip, 'user-agent': agent } }, { setHeader() {}, status(s) { st = s; return this }, json(b) { done([st, b.today, b.month, b.since]) } }) })

test('counts people once, per day and per period', async () => {
  at('2026-12-28T10:00:00Z')
  assert.deepEqual(await hit('1.1.1.1'), [200, 1, 1, '2026-12-28'])
  assert.deepEqual(await hit('1.1.1.1'), [200, 1, 1, '2026-12-28'])
  assert.deepEqual(await hit('2.2.2.2'), [200, 2, 2, '2026-12-28'])
  assert.deepEqual(await hit('3.3.3.3', 'Twitterbot/1.0'), [200, 2, 2, '2026-12-28'])
  at('2026-12-29T10:00:00Z')
  assert.deepEqual(await hit('1.1.1.1'), [200, 1, 2, '2026-12-28'])
  at('2027-01-28T00:10:00Z')
  assert.deepEqual(await hit('1.1.1.1'), [200, 1, 1, '2027-01-28'])
  assert.equal((await hit('1.1.1.1', 'Mozilla', 'GET'))[0], 405)
  assert.ok(!Object.values(sets).some(s => s.has('1.1.1.1')))
})
