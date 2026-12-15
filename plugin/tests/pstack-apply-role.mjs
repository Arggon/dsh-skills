// Regression: selecting any model in a panel role must not fail because of
// untouched seats still holding upstream slugs this host does not expose
// (reported: arena runners -> `model "claude-opus-5-5-high-fast" is not
// exposed by this host` when picking inherit-parent).
//
// Drives the real applyPstackRole path via the pstack_actions tool captured
// from a fake ctx. Run: node plugin/tests/pstack-apply-role.mjs
import { mkdtemp, mkdir, readFile, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { apply } from '../index.js'

const DETECTED = [
  'deepseek-account/deepseek-flash',
  'deepseek-account/deepseek-v4-pro',
  'deepseek-official/muse-ember-1.1-free',
  'opencode-go/beam-contributor',
  'opencode-go/deepseek-v4.1-flash',
  'opencode-go/glm-5.3',
  'opencode-go/muse-ember-1.1-free',
  'opencode/muse-ember-1.1-free',
]
const STALE_ARENA = 'claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh'

async function makeRepo() {
  const root = await mkdtemp(path.join(tmpdir(), 'pstack-role-'))
  await mkdir(path.join(root, 'docs', 'pstack'), { recursive: true })
  await mkdir(path.join(root, 'skills', 'poteto-mode'), { recursive: true })
  await writeFile(path.join(root, 'skills', 'poteto-mode', 'LICENSE'), 'MIT\n')
  await writeFile(path.join(root, 'docs', 'pstack', 'pstack-models.md'), [
    '# defaults: 3',
    '# budget: large (xhigh)',
    'bug-fix: claude-opus-5-5-xhigh-fast',
    `arena runners: ${STALE_ARENA}`,
    'arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh',
    '',
  ].join('\n'))
  return root
}

function fakeCtx() {
  const tools = new Map()
  const ctx = {
    get(name) {
      if (name === 'llm') return {
        async listProviders() { return [...new Set(DETECTED.map((d) => d.split('/')[0]))].map((id) => ({ id })) },
        async listModels(pid) { return DETECTED.filter((d) => d.startsWith(`${pid}/`)).map((d) => ({ id: d.slice(pid.length + 1) })) },
      }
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
const modelsPath = path.join(repoRoot, 'docs', 'pstack', 'pstack-models.md')
const { ctx, tools } = fakeCtx()
apply(ctx, { repoRoot })
const pstack = tools.get('pstack_actions')
if (!pstack) { console.log('FAIL  pstack_actions tool not registered'); process.exit(1) }

const applyRole = async (role, models) => {
  try {
    return await (await pstack.execute({ action: 'apply-role', role, models: models.join(', ') })).text
  } catch (error) {
    return `ERROR: ${error?.message ?? error}`
  }
}
const readConfig = () => readFile(modelsPath, 'utf8')

// 1. Reported bug: pick inherit-parent for arena seat 1; seats 2-3 untouched.
let text = await applyRole('arena runners', ['inherit-parent', 'claude-opus-5-5-high-fast', 'gemini-4-neon-xhigh'])
check('arena: inherit-parent saves despite stale seats 2-3', text.includes('set to inherit-parent'), text.split('\n')[0])
let cfg = await readConfig()
check('arena: untouched stale seats preserved verbatim', cfg.includes(`arena runners: inherit-parent, claude-opus-5-5-high-fast, gemini-4-neon-xhigh`), cfg.match(/^arena runners:.*$/m)?.[0] ?? '(line missing)')

// 2. Same with a detected model picked explicitly.
text = await applyRole('arena runners', ['opencode-go/glm-5.3', 'claude-opus-5-5-high-fast', 'gemini-4-neon-xhigh'])
check('arena: detected model saves despite stale seats', text.includes('set to opencode-go/glm-5.3'), text.split('\n')[0])

// 3. Single role whose stored value is stale: picking a valid alias works.
text = await applyRole('bug-fix', ['auto'])
check('single: stale stored value does not block picking auto', text.includes('set to auto'), text.split('\n')[0])

// 4. Judge pool: only the head is being changed; tail preserved untouched.
text = await applyRole('arena cross-judge pool', ['inherit-parent', 'gemini-4-neon-xhigh'])
check('judge pool: head change saves, stale tail preserved', text.includes('set to inherit-parent'), text.split('\n')[0])

// 5. A *changed* seat must still be validated: unknown slug is rejected and
// the file is left untouched.
text = await applyRole('bug-fix', ['totally-made-up/model-9'])
cfg = await readConfig()
check('changed seat with unknown slug still rejected', text.startsWith('ERROR:') && /not exposed/.test(text) && /^bug-fix: auto$/m.test(cfg), text.split('\n')[0])

console.log(failures === 0 ? '\nALL PASS' : `\n${failures} FAILURE(S)`)
process.exit(failures === 0 ? 0 : 1)
