// Puts the fonts and the bear inside src/index.html and writes the finished page to site/index.html.
// `node build.mjs --check` only tells whether site/index.html is up to date.
import { readFileSync, writeFileSync } from 'node:fs'
const at = p => new URL(p, import.meta.url)
const b64 = p => readFileSync(at(p)).toString('base64')
const fonts = [
  ['Besley', '400 900', 'besley-latin-wght-normal'],
  ['Source Serif 4', '400', 'source-serif-4-latin-400-normal'],
  ['Source Serif 4', '600', 'source-serif-4-latin-600-normal'],
].map(([name, weight, file]) => `@font-face{font-family:"${name}";font-weight:${weight};font-display:swap;src:url(data:font/woff2;base64,${b64(`src/fonts/${file}.woff2`)}) format("woff2")}`).join('\n')
const html = readFileSync(at('src/index.html'), 'utf8')
  .replace('%%FONTS%%', () => fonts)
  .replace('%%BEAR%%', () => 'data:image/jpeg;base64,' + b64('src/bear.jpg'))
const same = readFileSync(at('site/index.html'), 'utf8') === html
if (process.argv.includes('--check')) {
  if (!same) { console.error('site/index.html is old. Run: npm run build'); process.exit(1) }
  console.log('site/index.html is up to date')
} else {
  writeFileSync(at('site/index.html'), html)
  console.log(same ? 'nothing changed' : 'site/index.html written')
}
