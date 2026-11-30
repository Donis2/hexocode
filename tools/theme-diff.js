// Compare a pristine theme tarball against the live theme, ignoring line endings.
// usage: node tools/theme-diff.js <extracted-tarball-dir> [live-theme-dir]
const fs = require('fs')
const path = require('path')
const crypto = require('crypto')

const NEW = process.argv[2] || '.dsh-tmp/v573/package'
const CUR = process.argv[3] || 'themes/butterfly'
const SKIP = new Set(['.git', '.gitignore', 'node_modules'])

const norm = (buf) => {
  // strip BOM, normalize CRLF -> LF, drop trailing ws per line
  let s = buf.toString('utf8').replace(/^\uFEFF/, '')
  return s.replace(/\r\n/g, '\n').replace(/[ \t]+$/gm, '')
}
const hash = (p) => crypto.createHash('sha1').update(norm(fs.readFileSync(p))).digest('hex')

function walk(dir, base, out) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue
    const full = path.join(dir, e.name)
    const rel = base ? base + '/' + e.name : e.name
    if (e.isDirectory()) walk(full, rel, out)
    else out.set(rel, full)
  }
  return out
}

const a = walk(NEW, '', new Map())
const b = walk(CUR, '', new Map())

const onlyNew = []   // shipped by 5.7.3 but missing in my tree  -> I deleted them
const onlyCur = []   // my additions
const modified = []

for (const [rel, p] of a) {
  if (!b.has(rel)) { onlyNew.push(rel); continue }
  if (hash(p) !== hash(b.get(rel))) modified.push(rel)
}
for (const rel of b.keys()) if (!a.has(rel)) onlyCur.push(rel)

console.log('=== MODIFIED (I changed these) : ' + modified.length + ' ===')
modified.sort().forEach(f => console.log('  ' + f))
console.log('\n=== ONLY IN MY TREE (added) : ' + onlyCur.length + ' ===')
onlyCur.sort().forEach(f => console.log('  ' + f))
console.log('\n=== SHIPPED BY 5.7.3 BUT MISSING HERE (deleted) : ' + onlyNew.length + ' ===')
onlyNew.sort().forEach(f => console.log('  ' + f))
