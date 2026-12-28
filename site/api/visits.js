// Counts readers without keeping who they are.
// Each visitor becomes a one-way hash that changes every period, and only goes into a
// HyperLogLog: a counter that can say how many different hashes it saw, but never list them.
const { createHmac } = require('crypto')

const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN
const LAUNCH = '2026-12-28'
const START = 28 // the monthly count starts over on the 28th, the day the paper launched

const iso = d => d.toISOString().slice(0, 10)
function period(now) {
  const m = now.getUTCDate() >= START ? now.getUTCMonth() : now.getUTCMonth() - 1
  const since = iso(new Date(Date.UTC(now.getUTCFullYear(), m, START)))
  return since < LAUNCH ? LAUNCH : since
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store')
  if (req.method !== 'POST') return res.status(405).json({ error: 'POST only' })
  if (!URL_ || !TOKEN) return res.status(503).json({ error: 'No database connected yet' })

  const ip = String(req.headers['x-real-ip'] || req.headers['x-forwarded-for'] || '').split(',')[0].trim()
  const agent = String(req.headers['user-agent'] || '')
  const now = new Date(), day = iso(now), since = period(now)
  const dayKey = `readers:day:${day}`, monthKey = `readers:month:${since}`
  const hash = salt => createHmac('sha256', TOKEN).update(`${salt}|${ip}|${agent}`).digest('hex').slice(0, 24)

  const person = ip && agent && !/bot|crawl|spider|preview|headless|curl|python/i.test(agent)
  const cmds = [['PFCOUNT', dayKey], ['PFCOUNT', monthKey]]
  if (person) cmds.unshift(
    ['PFADD', dayKey, hash(day)], ['EXPIRE', dayKey, 3 * 86400],
    ['PFADD', monthKey, hash(since)], ['EXPIRE', monthKey, 70 * 86400])

  try {
    const r = await fetch(`${URL_}/pipeline`, { method: 'POST', headers: { Authorization: `Bearer ${TOKEN}` }, body: JSON.stringify(cmds) })
    if (!r.ok) throw Error(`database answered ${r.status}`)
    const [today, month] = (await r.json()).slice(-2).map(x => x.result)
    if (![today, month].every(Number.isInteger)) throw Error('unexpected answer')
    res.status(200).json({ today, month, since })
  } catch (e) {
    console.error(e)
    res.status(502).json({ error: 'The counter is resting' })
  }
}
