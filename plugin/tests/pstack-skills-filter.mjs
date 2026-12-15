// Regression: the pstack panel must list only pstack-port skills, not every
// directory under skills/. The port is exactly the skills carrying an
// upstream LICENSE (docs/pstack/README.md; scripts/migrate-pstack.py expects
// 60). Local skills without LICENSE (e.g. blood, baku) must not appear.
//
// Drives the real pstack_actions state path via a fake ctx.
// Run: node plugin/tests/pstack-skills-filter.mjs
import { mkdtemp, mkdir, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { apply } from '../index.js'

const LICENSED = ['poteto-mode', 'setup-pstack', 'architect']
const UNLICENSED = ['blood', 'baku', 'design']

async function makeRepo() {
  const root = await mkdtemp(path.join(tmpdir(), 'pstack-skills-'))
  await mkdir(path.join(root, 'docs', 'pstack'), { recursive: true })
  await writeFile(path.join(root, 'docs', 'pstack', 'pstack-models.md'), '# budget: large\n')
  for (const name of LICENSED) {
    const dir = path.join(root, 'skills', name)
    await mkdir(dir, { recursive: true })
    await writeFile(path.join(dir, 'LICENSE'), 'MIT\n')
    await writeFile(path.join(dir, 'SKILL.md'), `---\nname: ${name}\ndescription: "Fixture ${name}"\n---\n\nBody.\n`)
  }
  for (const name of UNLICENSED) {
    const dir = path.join(root, 'skills', name)
    await mkdir(dir, { recursive: true })
    await writeFile(path.join(dir, 'SKILL.md'), `---\nname: ${name}\ndescription: "Fixture ${name}"\n---\n\nBody.\n`)
  }
  // A directory named LICENSE is not a regular file: must not count.
  const fake = path.join(root, 'skills', 'fake-licensed', 'LICENSE')
  await mkdir(fake, { recursive: true })
  return root
}

function fakeCtx() {
  const tools = new Map()
  const ctx = {
    get(name) {
      if (name === 'llm') return null
      if (name === 'agentPresets') return { async list() { return [] }, async register() { return () => {} } }
      return undefined
    },
    tools: { register(def) { tools.set(def.name, def) } },
    effect() {},
    logger: { warn() {} },
    plugin() { return Promise.resolve() },
  }
  return { ctx, tools }
}

let failures = 0
const check = (name, ok, extra = '') => {
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${extra ? ` — ${extra}` : ''}`)
  if (!ok) failures++
}

const repoRoot = await makeRepo()
const { ctx, tools } = fakeCtx()
apply(ctx, { repoRoot })
const pstack = tools.get('pstack_actions')
if (!pstack) { console.log('FAIL  pstack_actions tool not registered'); process.exit(1) }

const text = (await pstack.execute({ action: 'state' })).text
const line = text.split('\n').find((l) => l.startsWith('skills ('))
check('state reports a skills line', typeof line === 'string', line ?? '(missing)')
const listed = line ? line.slice(line.indexOf(':') + 2).split(', ').map((s) => s.trim()).filter(Boolean) : []
check('only LICENSE-carrying skills are listed', JSON.stringify(listed) === JSON.stringify([...LICENSED].sort()), listed.join(', '))
for (const name of UNLICENSED) check(`excludes ${name}`, !listed.includes(name))
check('excludes non-file LICENSE dir', !listed.includes('fake-licensed'))

console.log(failures === 0 ? '\nALL PASS' : `\n${failures} FAILURE(S)`)
process.exit(failures === 0 ? 0 : 1)
