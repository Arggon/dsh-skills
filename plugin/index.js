/**
 * dsh-skills Host plugin.
 *
 * Registers the `dsh_skills` model tool (agents discovery + evals on demand)
 * and keeps `skills/<name>/agents/<id>.md` definitions published as agent
 * presets. Skill discovery itself is handled by dsh-skill-filesystem over
 * the same repository (see cordis.patch.yml); this plugin never replaces it.
 *
 * @module @local/dsh-skills
 */

import { watch } from 'node:fs'
import { mkdir, readdir, readFile, stat, writeFile } from 'node:fs/promises'
import { spawn } from 'node:child_process'
import { homedir } from 'node:os'
import path from 'node:path'

let CordisService = null
let bindTypertRemote = null
let RemoteErrorCtor = null
// The bundle is installed linked into the profile; its own node_modules has
// no DSH packages, and several DSH packages are not visible from the CLI
// anchor. Resolve through the installation root ($DSH_INSTALL_DIR is
// apps/cli; its parent is the checkout root in source layouts) by walking
// candidate anchors until the specifier resolves.
async function loadDshModule(specifier, installDir) {
  const anchorFiles = []
  if (installDir) {
    // apps/cli itself, the checkout root, and a bundled sibling package:
    // workspace packages like dsh-typert-protocol are only reachable from
    // other workspace packages' node_modules, not from the CLI anchor.
    anchorFiles.push(
      path.join(installDir, 'package.json'),
      path.join(path.dirname(installDir), 'package.json'),
      path.join(installDir, 'node_modules', '@deepseek-ai', 'dsh-goal', 'package.json'),
      path.join(installDir, 'node_modules', '@deepseek-ai', 'dsh-schedule', 'package.json'),
    )
  }
  for (const anchorFile of anchorFiles) {
    try {
      const { createRequire } = await import('node:module')
      const req = createRequire(anchorFile)
      const resolved = req.resolve(specifier)
      return await import(new URL(`file://${resolved}`).href)
    } catch {
      // try the next anchor
    }
  }
  return import(specifier)
}
try {
  const installDir = process.env.DSH_INSTALL_DIR
  const cordis = await loadDshModule('@deepseek-ai/cordis', installDir)
  CordisService = cordis.Service
  const typert = await loadDshModule('@deepseek-ai/dsh-typert-protocol', installDir)
  bindTypertRemote = typert.bindTypertRemote
  RemoteErrorCtor = typert.RemoteError
} catch {
  CordisService = null
}

export const name = 'dsh-skills'
export const inject = ['tools']

const KEBAB = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
const AGENT_FILENAME = /^([a-z0-9]+(?:-[a-z0-9]+)*)\.md$/
const MAX_OUTPUT_CHARS = 12000
const MAX_FILE_CHARS = 20000
const RUN_TIMEOUT_MS = 300000

function isKebab(value) {
  return typeof value === 'string' && KEBAB.test(value)
}

function parseFrontmatter(text) {
  if (!text.startsWith('---\n') && !text.startsWith('---\r\n')) return null
  const end = text.indexOf('\n---', 3)
  if (end === -1) return null
  const head = text.slice(3, end)
  const fields = {}
  let currentKey = null
  // Block scalars (`description: >-` followed by indented lines) fold their
  // indented continuation into one line with single spaces, as YAML does.
  // Without this the header value stays the literal `>-` and the text is lost.
  let blockKey = null
  let blockLines = []
  const flushBlock = () => {
    if (blockKey) fields[blockKey] = blockLines.map((line) => line.trim()).filter(Boolean).join(' ')
    blockKey = null
    blockLines = []
  }
  for (const rawLine of head.split(/\r?\n/)) {
    const line = rawLine.replace(/\s+$/, '')
    if (!line.trim()) continue
    if (blockKey && /^\s+/.test(line) && !/^\s+-\s+/.test(line)) {
      blockLines.push(line)
      continue
    }
    flushBlock()
    const item = line.match(/^\s+-\s+(.*)$/)
    if (item && currentKey) {
      const list = Array.isArray(fields[currentKey]) ? fields[currentKey] : []
      list.push(item[1].trim().replace(/^["']|["']$/g, ''))
      fields[currentKey] = list
      continue
    }
    const match = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/)
    if (!match) continue
    currentKey = match[1]
    const value = match[2].trim()
    if (/^[>|][+-]?\d*$/.test(value)) {
      blockKey = currentKey
      blockLines = []
      fields[currentKey] = ''
      continue
    }
    if (value === '') fields[currentKey] = []
    else if (value.startsWith('[') && value.endsWith(']')) {
      fields[currentKey] = value.slice(1, -1).split(',').map((part) => part.trim().replace(/^["']|["']$/g, '')).filter(Boolean)
    } else {
      fields[currentKey] = value.replace(/^["']|["']$/g, '')
    }
  }
  flushBlock()
  let body = text.slice(end + 1).replace(/^\n---[^\n]*\n?/, '')
  body = body.replace(/^\r?\n/, '')
  return { fields, body }
}

// Description shown next to each skill name in the panel. Read from the
// frontmatter `description` of SKILL.md; a skill without a readable
// description simply has no entry and the panel shows only its name.
async function readSkillDescriptions(skillsDir, skillNames) {
  const descriptions = {}
  for (const name of skillNames) {
    let text
    try {
      text = await readFile(path.join(skillsDir, name, 'SKILL.md'), 'utf8')
    } catch {
      continue
    }
    const parsed = parseFrontmatter(text)
    const description = parsed?.fields?.description
    if (typeof description === 'string' && description.trim()) {
      descriptions[name] = description.trim()
    }
  }
  return descriptions
}

async function readAgentDefinitions(skillsDir) {
  const definitions = []
  const warnings = []
  let skillNames
  try {
    skillNames = await readdir(skillsDir, { withFileTypes: true })
  } catch {
    return { definitions, warnings }
  }
  for (const entry of skillNames) {
    if (!entry.isDirectory() || !isKebab(entry.name)) continue
    const agentsDir = path.join(skillsDir, entry.name, 'agents')
    let files
    try {
      files = await readdir(agentsDir, { withFileTypes: true })
    } catch {
      continue
    }
    for (const file of files) {
      if (!file.isFile()) continue
      const match = file.name.match(AGENT_FILENAME)
      if (!match) continue
      const id = match[1]
      const filePath = path.join(agentsDir, file.name)
      let text
      try {
        text = await readFile(filePath, 'utf8')
      } catch (error) {
        warnings.push(`${filePath}: unreadable (${error?.message ?? error})`)
        continue
      }
      const parsed = parseFrontmatter(text)
      if (!parsed) {
        warnings.push(`${filePath}: missing or unterminated frontmatter; skipped`)
        continue
      }
      const name = parsed.fields.name
      if (!isKebab(name)) {
        warnings.push(`${filePath}: frontmatter "name" must be kebab-case; skipped`)
        continue
      }
      if (name !== id) {
        warnings.push(`${filePath}: frontmatter name "${name}" does not match file name "${id}"; skipped`)
        continue
      }
      if (!parsed.body.trim()) {
        warnings.push(`${filePath}: empty body; skipped`)
        continue
      }
      const tools = Array.isArray(parsed.fields.tools) ? parsed.fields.tools.filter((tool) => typeof tool === 'string' && tool.trim()) : []
      definitions.push({
        id: `${entry.name}-${name}`,
        skill: entry.name,
        name,
        description: typeof parsed.fields.description === 'string' ? parsed.fields.description : undefined,
        body: parsed.body,
        tools,
        filePath,
      })
    }
  }
  definitions.sort((a, b) => a.id.localeCompare(b.id))
  return { definitions, warnings }
}

function definitionBody(definition) {
  const lines = []
  lines.push(`You are the "${definition.name}" subagent from the "${definition.skill}" skill in the dsh-skills repository.`)
  lines.push('')
  lines.push(definition.body.trim())
  if (definition.tools.length > 0) {
    lines.push('')
    lines.push(`Preferred tools for this role: ${definition.tools.join(', ')}.`)
  }
  return lines.join('\n')
}

async function listEvalSuites(repoRoot) {
  const evalsDir = path.join(repoRoot, 'evals')
  let entries
  try {
    entries = await readdir(evalsDir, { withFileTypes: true })
  } catch {
    return []
  }
  const suites = []
  for (const entry of entries) {
    if (!entry.isDirectory() || !isKebab(entry.name)) continue
    const dir = path.join(evalsDir, entry.name)
    const items = await readdir(dir).catch(() => [])
    const hasTasks = items.includes('tasks.json')
    if (!hasTasks && !items.includes('OPTIMIZATION.md')) continue
    suites.push({ name: entry.name, dir, files: items.sort() })
  }
  suites.sort((a, b) => a.name.localeCompare(b.name))
  return suites
}

function bounded(text, max = MAX_OUTPUT_CHARS) {
  if (text.length <= max) return text
  return `${text.slice(0, max)}\n… [truncated ${text.length - max} chars]`
}

async function showEval(repoRoot, name) {
  if (!isKebab(name)) throw new Error(`invalid skill name "${name}"`)
  const dir = path.join(repoRoot, 'evals', name)
  let info
  try {
    info = await stat(dir)
  } catch {
    throw new Error(`no eval suite for skill "${name}"`)
  }
  if (!info.isDirectory()) throw new Error(`no eval suite for skill "${name}"`)
  const files = (await readdir(dir)).sort()
  const parts = [`Eval suite: evals/${name}/`, `Files: ${files.join(', ')}`, '']
  for (const candidate of ['tasks.json', 'OPTIMIZATION.md', 'README.md']) {
    if (!files.includes(candidate)) continue
    try {
      const content = await readFile(path.join(dir, candidate), 'utf8')
      parts.push(`--- ${candidate} ---`)
      parts.push(bounded(content, MAX_FILE_CHARS))
      parts.push('')
    } catch {
      // best effort: a suite without the file still lists
    }
  }
  const graders = files.filter((file) => file === 'graders' || file === 'fixtures' || file === 'instructions' || file === 'oracles')
  if (graders.length > 0) parts.push(`Subdirectories: ${graders.join(', ')}`)
  parts.push('Run: scripts/run-evals.sh <name> or the dsh_skills tool with action "run".')
  return bounded(parts.join('\n'))
}

function runEval(repoRoot, args, signal) {
  return new Promise((resolve, reject) => {
    const argv = [path.join(repoRoot, 'scripts', 'run-evals.sh'), args.name]
    if (args.tasks) argv.push('--tasks', args.tasks)
    if (args.trials !== undefined) argv.push('--trials', String(args.trials))
    if (args.arm) argv.push('--arm', args.arm)
    if (args.runId) argv.push('--run-id', args.runId)
    const child = spawn('bash', argv, { cwd: repoRoot, signal, env: process.env })
    let stdout = ''
    let stderr = ''
    const timer = setTimeout(() => child.kill('SIGTERM'), RUN_TIMEOUT_MS)
    child.stdout?.on('data', (chunk) => { stdout += chunk })
    child.stderr?.on('data', (chunk) => { stderr += chunk })
    child.on('error', (error) => {
      clearTimeout(timer)
      reject(error)
    })
    child.on('close', (code) => {
      clearTimeout(timer)
      const body = [stdout.trim(), stderr.trim()].filter(Boolean).join('\n')
      resolve({ exitCode: code ?? -1, output: bounded(body || '(no output)') })
    })
  })
}

function toJsonSchema(spec) {
  const properties = {}
  for (const [key, field] of Object.entries(spec)) {
    const property = { type: field.type, description: field.description }
    if (field.minLength !== undefined) property.minLength = field.minLength
    if (field.minimum !== undefined) property.minimum = field.minimum
    if (field.maximum !== undefined) property.maximum = field.maximum
    if (field.enum) property.enum = field.enum
    properties[key] = property
  }
  return {
    type: 'object',
    additionalProperties: false,
    properties,
    required: Object.keys(spec).filter((key) => spec[key].required),
  }
}

function toolText(value) {
  return [{ type: 'text', text: typeof value === 'string' ? value : JSON.stringify(value, null, 2) }]
}

// ---------------------------------------------------------------------------
// pstack (DSH port in this repo): shared state + Remote service + model tool.
// One implementation backs both the sidebar panel (via Remote) and the
// `pstack_actions` tool, per user-actions guidance.
//
// Source of truth is docs/pstack/pstack-models.md in this repository — the
// same plain file skills/poteto-mode and skills/setup-pstack read and write
// (see docs/pstack/dsh-adapter.md). One line per role; values are real model
// ids the host exposes (detected live via ctx.llm) or the aliases
// inherit-parent/auto (run on the parent session model). Upstream slugs in
// the shipped file are historical defaults: they are shown as-is until the
// user remaps the role, never silently rewritten.
// ---------------------------------------------------------------------------

const PSTACK_ROLES = [
  'feature, refactoring',
  'bug-fix',
  'perf-issue',
  'hillclimb',
  'judgment and prose',
  'arena runners',
  'arena cross-judge pool',
  'swarm workers',
  'interrogate reviewers',
]
const PSTACK_ROLE_KIND = {
  'feature, refactoring': 'single',
  'bug-fix': 'single',
  'perf-issue': 'single',
  hillclimb: 'single',
  'judgment and prose': 'single',
  'arena runners': 'panel',
  'arena cross-judge pool': 'judge-pool',
  'swarm workers': 'single',
  'interrogate reviewers': 'panel',
}
const PSTACK_ALIASES = ['inherit-parent', 'auto']
// Preset starting points only; each entry is a single model id (not a tier).
// Panel presets keep their fan-out length: the first seat takes the preset
// model, later seats keep whatever model they already have.
const PSTACK_BUDGETS = {
  large: 'opencode-go/beam-contributor',
  medium: 'opencode-go/deepseek-v4.1-flash',
  small: 'opencode-go/glm-5.3',
}

function pstackModelsPath(repoRoot) {
  return path.join(repoRoot, 'docs', 'pstack', 'pstack-models.md')
}

function parsePstackConfig(text) {
  const parsed = { defaults: undefined, budget: undefined, roles: {} }
  if (!text) return parsed
  for (const rawLine of text.split(/\r?\n/)) {
    const line = rawLine.trim()
    if (line.startsWith('#')) {
      const budget = line.match(/^#\s*budget:\s*(\S+)/)
      if (budget) parsed.budget = budget[1]
      const defaults = line.match(/^#\s*defaults:\s*(\S+)/)
      if (defaults) parsed.defaults = defaults[1]
      continue
    }
    const match = line.match(/^([^:]+):\s*(.+?)\s*$/)
    if (!match) continue
    const key = match[1].trim()
    const value = match[2].trim()
    if (PSTACK_ROLES.includes(key)) {
      parsed.roles[key] = value.split(',').map((part) => part.trim()).filter(Boolean)
    }
  }
  return parsed
}

function serializePstackConfig(config) {
  const lines = [
    '# pstack model configuration. One line per role. Delete a line to fall back to the skill default.',
    '# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit `model`). Alias entries in a panel list still count toward its fan-out.',
  ]
  if (config.defaults) lines.push(`# defaults: ${config.defaults}`)
  if (config.budget) {
    const label = { large: 'xhigh', medium: 'high', small: 'medium' }[config.budget]
    lines.push(label ? `# budget: ${config.budget} (${label})` : `# budget: ${config.budget}`)
  }
  for (const role of PSTACK_ROLES) {
    const models = config.roles?.[role]
    if (models && models.length > 0) lines.push(`${role}: ${models.join(', ')}`)
  }
  return `${lines.join('\n')}\n`
}

function failRemote(message, code = 'gateway/bad-request') {
  if (RemoteErrorCtor) throw new RemoteErrorCtor(code, message, {})
  throw new Error(message)
}

async function detectPstackModels(ctx) {
  const llm = ctx && typeof ctx.get === 'function' ? ctx.get('llm') : undefined
  if (!llm || typeof llm.listProviders !== 'function' || typeof llm.listModels !== 'function') return []
  let providers = []
  try {
    providers = await llm.listProviders()
  } catch {
    return []
  }
  const models = []
  for (const provider of providers ?? []) {
    const providerId = provider?.id
    if (typeof providerId !== 'string' || !providerId) continue
    let listed = []
    try {
      listed = await llm.listModels(providerId)
    } catch {
      listed = []
    }
    for (const model of listed ?? []) {
      if (typeof model?.id !== 'string' || !model.id) continue
      // Some adapters already return fully-qualified ids
      // ("opencode-go/beam-contributor"); never double the prefix.
      const prefix = `${providerId}/`
      const qualified = model.id.startsWith(prefix) ? model.id : `${prefix}${model.id}`
      models.push({
        id: qualified,
        provider: providerId,
        name: typeof model.name === 'string' && model.name ? model.name : model.id,
      })
    }
  }
  models.sort((a, b) => a.id.localeCompare(b.id))
  return models
}

async function readPstackState(ctx, repoRoot) {
  const modelsPath = pstackModelsPath(repoRoot)
  let configText = ''
  try {
    configText = await readFile(modelsPath, 'utf8')
  } catch {
    configText = ''
  }
  const parsed = parsePstackConfig(configText)
  const skillsDir = path.join(repoRoot, 'skills')
  let skillNames = []
  try {
    const entries = await readdir(skillsDir, { withFileTypes: true })
    const dirs = entries.filter((entry) => entry.isDirectory()).map((entry) => entry.name).sort()
    // The pstack port is exactly the skills carrying an upstream LICENSE
    // (docs/pstack/README.md); other skills/ dirs are local skills, not pstack.
    skillNames = (await Promise.all(dirs.map(async (name) => {
      try {
        return (await stat(path.join(skillsDir, name, 'LICENSE'))).isFile() ? name : null
      } catch {
        return null
      }
    }))).filter(Boolean)
  } catch {
    skillNames = []
  }
  // Subagent briefs shipped by the port (adapter contract, not a registry):
  // poteto-agent lives in poteto-mode's references, comment-sicko in
  // no-comments'. Surface exactly those the repo actually contains.
  const agents = []
  for (const candidate of [
    { name: 'poteto-agent', rel: 'skills/poteto-mode/references/poteto-agent.md' },
    { name: 'comment-sicko', rel: 'skills/no-comments/references/comment-sicko.md' },
  ]) {
    try {
      const info = await stat(path.join(repoRoot, candidate.rel))
      if (info.isFile()) agents.push(candidate.name)
    } catch {
      // absent brief: not listed
    }
  }
  const present = skillNames.length > 0
  const roles = {}
  for (const role of PSTACK_ROLES) {
    roles[role] = {
      kind: PSTACK_ROLE_KIND[role],
      models: parsed.roles[role] && parsed.roles[role].length > 0 ? [...parsed.roles[role]] : null,
    }
  }
  return {
    present,
    root: repoRoot,
    modelsPath,
    budget: parsed.budget ?? 'large',
    defaults: parsed.defaults ?? '3',
    roles,
    models: await detectPstackModels(ctx),
    aliases: [...PSTACK_ALIASES],
    skills: skillNames,
    // Additive on purpose: `skills` stays string[] for every existing
    // consumer (tool text, panel list, strict client schema). The panel
    // looks the description up by name; a missing entry renders name only.
    skillDescriptions: await readSkillDescriptions(skillsDir, skillNames),
    agents,
    version: present ? 'dsh-port' : null,
  }
}

function validateModelValue(value, detected) {
  if (typeof value !== 'string' || !value.trim()) failRemote('model value must be a non-empty string')
  const v = value.trim()
  if (PSTACK_ALIASES.includes(v)) return v
  if (detected.length > 0 && !detected.some((model) => model.id === v)) {
    failRemote(`model "${v}" is not exposed by this host (detected: ${detected.map((m) => m.id).join(', ')})`)
  }
  return v
}

async function applyPstackBudget(ctx, repoRoot, budget) {
  if (!Object.hasOwn(PSTACK_BUDGETS, budget)) failRemote(`unknown pstack budget "${budget}"`)
  const presetModel = PSTACK_BUDGETS[budget]
  const state = await readPstackState(ctx, repoRoot)
  const nextRoles = {}
  for (const role of PSTACK_ROLES) {
    const current = state.roles[role]?.models
    if (current && current.length > 0) {
      nextRoles[role] = current.every((v) => PSTACK_ALIASES.includes(v)) ? [...current] : [presetModel, ...current.slice(1)]
    } else {
      nextRoles[role] = [presetModel]
    }
  }
  const config = { defaults: state.defaults, budget, roles: nextRoles }
  await mkdir(path.dirname(state.modelsPath), { recursive: true })
  await writeFile(state.modelsPath, serializePstackConfig(config), 'utf8')
  return readPstackState(ctx, repoRoot)
}

async function applyPstackRole(ctx, repoRoot, role, models) {
  if (!PSTACK_ROLES.includes(role)) failRemote(`unknown pstack role "${role}"`)
  if (!Array.isArray(models) || models.length === 0) failRemote(`role "${role}" needs at least one model`)
  const state = await readPstackState(ctx, repoRoot)
  const detected = state.models
  const existing = state.roles[role]?.models ?? []
  // Only seats whose value actually changes are validated. The panel sends
  // the whole list back (new head + untouched seats), and stored seats can
  // legitimately hold upstream slugs this host no longer exposes; revalidating
  // them blocked every pick in the role (e.g. choosing inherit-parent in
  // arena runners failed on a stale claude-opus seat). Unchanged seats pass
  // through verbatim; pstack skills already map or drop unexposed slugs when
  // they spawn (see docs/pstack/dsh-adapter.md).
  const values = models.map((value, i) => {
    const v = typeof value === 'string' ? value.trim() : value
    return typeof v === 'string' && v === existing[i] ? v : validateModelValue(value, detected)
  })
  const kind = PSTACK_ROLE_KIND[role]
  let next
  if (kind === 'single') {
    next = [values[0]]
  } else if (kind === 'panel') {
    // One subagent per entry: keep the fan-out length, replace seats in order.
    next = existing.length > 0 ? values.map((v, i) => v ?? existing[i]).filter(Boolean) : values
    while (next.length < existing.length) next.push(existing[next.length])
  } else {
    // judge-pool: ordered preference list; keep exactly what was sent.
    next = values
  }
  const roles = {}
  for (const r of PSTACK_ROLES) {
    const modelsNow = r === role ? next : state.roles[r]?.models
    if (modelsNow && modelsNow.length > 0) roles[r] = modelsNow
  }
  const config = { defaults: state.defaults, budget: state.budget, roles }
  await mkdir(path.dirname(state.modelsPath), { recursive: true })
  await writeFile(state.modelsPath, serializePstackConfig(config), 'utf8')
  return readPstackState(ctx, repoRoot)
}

const PSTACK_METHODS = ['state', 'applyBudget', 'applyRole']

function markRemoteMethods(cls) {
  if (!cls) return
  const descriptor = '@deepseek-ai/dsh-typert-protocol/remote-methods'
  Object.defineProperty(cls.prototype, descriptor, {
    configurable: true,
    enumerable: false,
    writable: false,
    value: Object.freeze({
      version: 1,
      methods: Object.freeze(PSTACK_METHODS.map((method) => Object.freeze({
        method,
        invocation: Object.freeze({ kind: 'direct' }),
      }))),
    }),
  })
}

let PstackService = null
if (CordisService && bindTypertRemote) {
  PstackService = class PstackService extends CordisService {
    static inject = []
    constructor(ctx) {
      super(ctx, 'pstack')
      this.typertRemote = bindTypertRemote(this, 'pstack')
      this.repoRoot = typeof ctx.__dshSkillsRepoRoot === 'string' ? ctx.__dshSkillsRepoRoot : process.cwd()
      // Own-property copies of the Remote methods. The gateway resolves the
      // callable method through a traced service view (a Proxy created per
      // accessing context); in the live Host that view does not surface
      // prototype methods, which made every pstack/* call fail with
      // gateway/method-unavailable ("has no callable method") while the
      // in-process pstack_actions tool (direct instance) worked. Own
      // properties are returned verbatim by the view's get trap.
      for (const method of PSTACK_METHODS) {
        Object.defineProperty(this, method, {
          configurable: true,
          enumerable: true,
          writable: true,
          value: this[method],
        })
      }
    }
    async state() {
      return readPstackState(this.ctx, this.repoRoot)
    }
    // NOTE: single-identifier parameters only. The gateway's SRC fallback
    // derives parameter names from Function.prototype.toString() and
    // rejects destructuring/defaults/rest with signature-invalid, so the
    // wire request object is read through `request` here instead.
    async applyBudget(request) {
      const budget = request?.budget
      if (typeof budget !== 'string') failRemote('applyBudget requires { budget }')
      return applyPstackBudget(this.ctx, this.repoRoot, budget)
    }
    async applyRole(request) {
      const role = request?.role
      const models = request?.models
      if (typeof role !== 'string') failRemote('applyRole requires { role, models }')
      return applyPstackRole(this.ctx, this.repoRoot, role, models)
    }
  }
  markRemoteMethods(PstackService)
}

export function apply(ctx, config = {}) {
  const repoRoot = typeof config.repoRoot === 'string' && config.repoRoot ? path.resolve(config.repoRoot) : process.cwd()
  const skillsDir = path.join(repoRoot, 'skills')
  const registered = new Map()

  const unregisterAll = async () => {
    for (const [id, dispose] of [...registered.entries()]) {
      registered.delete(id)
      try {
        await dispose()
      } catch {
        // teardown is best effort
      }
    }
  }

  const syncAgents = async () => {
    const presets = ctx.get('agentPresets')
    if (!presets || typeof presets.register !== 'function') return { definitions: null, warnings: [], skipped: 'agentPresets unavailable' }
    let existing = new Set()
    try {
      const listed = typeof presets.list === 'function' ? await presets.list() : []
      existing = new Set((listed ?? []).map((preset) => preset?.id).filter((id) => typeof id === 'string'))
    } catch {
      existing = new Set()
    }
    const { definitions, warnings } = await readAgentDefinitions(skillsDir)
    const wanted = new Set(definitions.map((definition) => definition.id))
    for (const [id, dispose] of [...registered.entries()]) {
      if (!wanted.has(id)) {
        registered.delete(id)
        try { await dispose() } catch { /* best effort */ }
      }
    }
    for (const definition of definitions) {
      if (registered.has(definition.id)) continue
      // The registry throws on duplicate ids. This plugin can be mounted
      // several times (host row + one per preset), so the first mount wins
      // and later mounts must not spam the log.
      if (existing.has(definition.id)) continue
      try {
        const dispose = await presets.register({
          id: definition.id,
          name: `${definition.skill}/${definition.name}`,
          description: definition.description,
          plugins: [
            {
              id: 'persona',
              name: '@deepseek-ai/dsh-persona',
              config: { prefix: definitionBody(definition) },
            },
            {
              id: 'agent-instructions',
              name: '@deepseek-ai/dsh-agent-instructions',
              config: { maxBytes: 65536 },
            },
            {
              id: 'time-context',
              name: '@deepseek-ai/dsh-time-context',
            },
            {
              id: 'tool-bash',
              name: '@deepseek-ai/dsh-tool-bash',
            },
            {
              id: 'tool-fs',
              name: '@deepseek-ai/dsh-tool-fs',
            },
            {
              id: 'tool-fs-search',
              name: '@deepseek-ai/dsh-tool-fs-search',
            },
          ],
        })
        registered.set(definition.id, dispose)
      } catch (error) {
        warnings.push(`${definition.filePath}: preset registration failed (${error?.message ?? error})`)
      }
    }
    return { definitions, warnings }
  }

  const toolDefinition = {
    name: 'dsh_skills',
    host: 'independent',
    description: 'Query and run the dsh-skills repository: list eval suites, inspect one suite (tasks/graders/fixtures), run an eval, and list launchable subagent presets defined under skills/<name>/agents/. Skills themselves load with the skill tool.',
    parameters: toJsonSchema({
      action: { type: 'string', required: true, enum: ['list-evals', 'show-eval', 'run-eval', 'list-agents'], description: 'Operation to perform.' },
      name: { type: 'string', required: false, description: 'Skill name for show-eval (required) and run-eval (required).' },
      tasks: { type: 'string', required: false, description: 'Comma-separated eval task ids for run-eval, e.g. "T1,T2".' },
      trials: { type: 'number', required: false, minimum: 1, maximum: 10, description: 'Trials per task for run-eval.' },
      arm: { type: 'string', required: false, enum: ['both', 'with_skill', 'without_skill'], description: 'Which arms to run for run-eval.' },
      runId: { type: 'string', required: false, description: 'Run identifier recorded in eval results.' },
    }),
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          text: { type: 'string' },
        },
        required: ['text'],
      },
      render: (_args, value) => toolText(value.text),
    },
    async execute(args, exec) {
      const signal = exec?.signal
      if (args.action === 'list-evals') {
        const suites = await listEvalSuites(repoRoot)
        const text = suites.length === 0
          ? 'No eval suites found under evals/.'
          : suites.map((suite) => `${suite.name}: ${suite.files.join(', ')}`).join('\n')
        return { text }
      }
      if (args.action === 'show-eval') {
        if (!args.name) throw new Error('show-eval requires "name"')
        return { text: await showEval(repoRoot, args.name) }
      }
      if (args.action === 'run-eval') {
        if (!args.name) throw new Error('run-eval requires "name"')
        if (!isKebab(args.name)) throw new Error(`invalid skill name "${args.name}"`)
        const skillDir = path.join(skillsDir, args.name)
        const suiteDir = path.join(repoRoot, 'evals', args.name)
        const [skillOk, suiteOk] = await Promise.all([
          stat(skillDir).then((info) => info.isDirectory()).catch(() => false),
          stat(suiteDir).then((info) => info.isDirectory()).catch(() => false),
        ])
        if (!skillOk) throw new Error(`unknown skill "${args.name}"`)
        if (!suiteOk) throw new Error(`no eval suite for skill "${args.name}"`)
        const result = await runEval(repoRoot, args, signal)
        return { text: `exit ${result.exitCode}\n${result.output}` }
      }
      if (args.action === 'list-agents') {
        const { definitions, warnings, skipped } = await syncAgents()
        const lines = []
        if (skipped) lines.push(`(${skipped})`)
        for (const definition of definitions ?? []) {
          lines.push(`${definition.id} — ${definition.filePath}${definition.description ? `: ${definition.description}` : ''}`)
        }
        if (!definitions || definitions.length === 0) lines.push('No launchable subagent definitions under skills/*/agents/.')
        for (const warning of warnings) lines.push(`warning: ${warning}`)
        return { text: bounded(lines.join('\n')) }
      }
      throw new Error(`unknown action "${args.action}"`)
    },
  }

  // pstack Remote service: visible to the Client as ctx.remote.pstack.*.
  // A Service is only published inside a fiber, so register it as a class
  // plugin rather than constructing it directly.
  //
  // ORDERING + GUARDS (measured failure): this apply() runs once per preset
  // scope plus the Host row. In the composed web profile the preset rows
  // activate before the Host row, and ctx.tools.register() THROWS on a
  // duplicate tool name — an unguarded throw here killed the whole fiber
  // and rolled back every effect it had registered, including this service,
  // so the gateway never saw a callable pstack/state. The service therefore
  // registers FIRST, only from an unscoped (Host) context, and only once;
  // tool registration is guarded so a duplicate can never abort the fiber.
  let pstackServiceStarted = false
  // NOTE: dsh-agent-preset tags scoped contexts with a module-local
  // Symbol('dsh.scope') that no other package can read, so "unscoped" cannot
  // be tested from here. The boot-once guard that works is ctx.get():
  // whichever mount registers the service first stays visible to later
  // mounts, and they skip instead of colliding.
  if (PstackService && !pstackServiceStarted && !ctx.get('pstack')) {
    pstackServiceStarted = true
    // The service constructor reads its repo root from its own ctx; stamp it
    // on this context first so the child fiber inherits it.
    try { ctx.__dshSkillsRepoRoot = repoRoot } catch { /* read-only ctx: constructor falls back to cwd */ }
    try {
      const started = ctx.plugin(PstackService)
      if (started && typeof started.catch === 'function') {
        void started.catch((error) => {
          ctx.logger?.warn?.(`[dsh-skills] pstack service failed to register: ${error?.message ?? error}`)
        })
      }
    } catch (error) {
      ctx.logger?.warn?.(`[dsh-skills] pstack service failed to register: ${error?.message ?? error}`)
    }
  }

  const registerTool = (definition) => {
    try {
      ctx.tools.register(definition)
    } catch (error) {
      ctx.logger?.warn?.(`[dsh-skills] tool "${definition.name}" not registered (duplicate or unavailable): ${error?.message ?? error}`)
    }
  }
  registerTool(toolDefinition)

  const pstackToolDefinition = {
    name: 'pstack_actions',
    host: 'independent',
    description: 'Inspect and configure the DSH pstack port (real model per role, budget presets). Mirrors the sidebar pstack panel operations.',
    parameters: toJsonSchema({
      action: { type: 'string', required: true, enum: ['state', 'apply-budget', 'apply-role'], description: 'Operation to perform.' },
      budget: { type: 'string', required: false, enum: ['large', 'medium', 'small'], description: 'Budget preset for apply-budget.' },
      role: { type: 'string', required: false, description: 'Role name for apply-role, e.g. "bug-fix".' },
      models: { type: 'string', required: false, description: 'Comma-separated model ids for apply-role, e.g. "opencode-go/beam-contributor" or the aliases "inherit-parent"/"auto". One entry per seat for panel roles.' },
    }),
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          text: { type: 'string' },
        },
        required: ['text'],
      },
      render: (_args, value) => toolText(value.text),
    },
    async execute(args) {
      const svc = ctx.get('pstack')
      const state = svc ? await svc.state() : await readPstackState(ctx, repoRoot)
      if (args.action === 'state') {
        if (!state.present) return { text: `pstack skills not found under ${state.root}/skills` }
        const detected = (state.models ?? []).map((m) => m.id).join(', ') || '(none detected)'
        const lines = [
          `pstack (DSH port) at ${state.root}`,
          `config: ${state.modelsPath}`,
          `budget: ${state.budget} (defaults: ${state.defaults})`,
          `detected models: ${detected}`,
          `skills (${state.skills.length}): ${state.skills.join(', ')}`,
          `agents (${state.agents.length}): ${state.agents.join(', ') || '(none)'}`,
          '',
          'Roles:',
          ...PSTACK_ROLES.map((role) => `- ${role}: ${(state.roles[role]?.models ?? []).join(', ') || '(skill default)'}`),
        ]
        return { text: bounded(lines.join('\n')) }
      }
      if (args.action === 'apply-budget') {
        if (!args.budget) throw new Error('apply-budget requires "budget"')
        const next = svc ? await svc.applyBudget({ budget: args.budget }) : await applyPstackBudget(ctx, repoRoot, args.budget)
        return { text: `budget set to ${next.budget}; roles now: ${PSTACK_ROLES.map((role) => `${role}=${(next.roles[role]?.models ?? []).join('/')}`).join('; ')}` }
      }
      if (args.action === 'apply-role') {
        if (!args.role || !args.models) throw new Error('apply-role requires "role" and "models"')
        const models = args.models.split(',').map((part) => part.trim()).filter(Boolean)
        const next = svc ? await svc.applyRole({ role: args.role, models }) : await applyPstackRole(ctx, repoRoot, args.role, models)
        return { text: `role "${args.role}" set to ${(next.roles[args.role]?.models ?? []).join(', ')}` }
      }
      throw new Error(`unknown action "${args.action}"`)
    },
  }

  registerTool(pstackToolDefinition)

  ctx.effect(() => () => { void unregisterAll() })

  let syncPromise = null
  const scheduleSync = () => {
    if (syncPromise) return syncPromise
    syncPromise = Promise.resolve().then(async () => {
      try {
        const { warnings } = await syncAgents()
        for (const warning of warnings) ctx.logger?.warn?.(`[dsh-skills] ${warning}`)
      } catch (error) {
        ctx.logger?.warn?.(`[dsh-skills] agents sync failed: ${error?.message ?? error}`)
      } finally {
        syncPromise = null
      }
    })
    return syncPromise
  }

  void scheduleSync()

  const watcher = watch(skillsDir, { recursive: true }, (_event, filename) => {
    if (!filename) return
    const normalized = String(filename).split(path.sep).join('/')
    if (/^[^/]+\/agents\/[^/]+\.md$/.test(normalized)) void scheduleSync()
  })
  ctx.effect(() => () => watcher.close())
}
