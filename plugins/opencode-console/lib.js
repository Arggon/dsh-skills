/**
 * OpenCode Console data access for the DSH companion plugin.
 *
 * The official @opencode/console CLI owns sign-in and the workspace model
 * routes. This module only reads what that sign-in can see: active models,
 * Go usage meters, budget policies, usage spend, and identity. No token is
 * ever logged or returned to the client.
 */
import { execFile } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { access, mkdir, readFile, writeFile } from 'node:fs/promises'
import os from 'node:os'
import path from 'node:path'
import { promisify } from 'node:util'

const execFileAsync = promisify(execFile)

export const VERSION = '0.3.0'
export const DEFAULT_SERVER = 'https://opencode.ai/console'
export const DEFAULT_TTL_MS = 60_000
const REFRESH_MARGIN_MS = 5 * 60_000
const REQUEST_TIMEOUT_MS = 15_000

export const SIGN_IN_HINT = 'Not signed in to OpenCode Console. Run `npx @opencode/console setup deepseek-harness`, or sign in from the official Console plugin.'
export const EXPIRED_HINT = 'The OpenCode Console session expired and could not be refreshed. Run `npx @opencode/console login` and try again.'
export const REJECTED_HINT = 'OpenCode Console rejected the sign-in. Run `npx @opencode/console login` and try again.'

/** Keep the configured refresh interval inside a bounded range. */
export function clampTtl(value) {
  return typeof value === 'number' && Number.isFinite(value) ? Math.max(5_000, Math.min(600_000, value)) : DEFAULT_TTL_MS
}

/** Resolve the Console server URL; only https or localhost http is accepted. */
export function normalizeServer(value) {
  const raw = typeof value === 'string' && value.trim() ? value.trim() : DEFAULT_SERVER
  let url
  try {
    url = new URL(raw)
  } catch {
    return DEFAULT_SERVER
  }
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname)
  if (url.protocol !== 'https:' && !(url.protocol === 'http:' && local)) return DEFAULT_SERVER
  return `${url.origin}${url.pathname.replace(/\/+$/, '')}`
}

/** Data root the official Console CLI uses (`$XDG_DATA_HOME/opencode-console`). */
export function consoleDataRoot(env = process.env, home = env.HOME || os.homedir()) {
  const xdg = typeof env.XDG_DATA_HOME === 'string' && env.XDG_DATA_HOME.trim() ? env.XDG_DATA_HOME.trim() : null
  const base = xdg ?? path.join(home, '.local', 'share')
  return path.join(base, 'opencode-console')
}

async function readJsonFile(file) {
  try {
    return JSON.parse(await readFile(file, 'utf8'))
  } catch {
    return null
  }
}

async function fileExists(file) {
  try {
    await access(file)
    return true
  } catch {
    return false
  }
}

/** Parse `opencode-console token [--json]` output without assuming one shape. */
export function parseCliTokenOutput(text) {
  const trimmed = String(text ?? '').trim()
  if (!trimmed) return null
  try {
    const parsed = JSON.parse(trimmed)
    const token = parsed?.access_token ?? parsed?.accessToken ?? parsed?.access ?? parsed?.token
    return typeof token === 'string' && token.length > 0 ? token : null
  } catch {
    return /^[A-Za-z0-9._~+/=-]+$/.test(trimmed) ? trimmed : null
  }
}

/**
 * Ask the installed Console CLI for a fresh access token. The CLI owns the
 * cross-process lock and the single-use refresh token, so this plugin never
 * refreshes credentials itself.
 */
export async function spawnCliToken({ dataRoot, env = process.env }) {
  const cliDir = path.join(dataRoot, 'cli')
  const binaryName = process.platform === 'win32' ? 'opencode-console.exe' : 'opencode-console'
  const binary = path.join(cliDir, binaryName)
  const script = path.join(cliDir, 'index.js')
  const candidates = []
  if (await fileExists(binary)) candidates.push({ command: binary, args: ['token', '--json'] })
  if (await fileExists(script)) candidates.push({ command: process.execPath, args: [script, 'token', '--json'] })
  for (const candidate of candidates) {
    try {
      const { stdout } = await execFileAsync(candidate.command, candidate.args, {
        cwd: cliDir,
        timeout: 20_000,
        maxBuffer: 1024 * 1024,
        env: { ...process.env, ...env },
        windowsHide: true,
      })
      const token = parseCliTokenOutput(stdout)
      if (token) return token
    } catch {
      // Try the next CLI carrier; sign-in stays unavailable if none works.
    }
  }
  return null
}

/**
 * Resolve a usable Console credential. `OPENCODE_API_KEY` wins, then the
 * CLI's stored OAuth sign-in, refreshed through the CLI only when it is
 * near expiry.
 */
export async function resolveConsoleAuth(options = {}) {
  const env = options.env ?? process.env
  const home = options.home ?? env.HOME ?? os.homedir()
  const now = typeof options.now === 'number' ? options.now : Date.now()
  const spawn = typeof options.spawn === 'function' ? options.spawn : spawnCliToken
  const envServer = env.OPENCODE_CONSOLE_SERVER
  const envKey = typeof env.OPENCODE_API_KEY === 'string' ? env.OPENCODE_API_KEY.trim() : ''
  if (envKey) {
    return { status: 'ok', kind: 'key', token: envKey, server: normalizeServer(envServer) }
  }
  const root = consoleDataRoot(env, home)
  const credential = await readJsonFile(path.join(root, 'credential.json'))
  const server = normalizeServer(credential?.server ?? envServer)
  if (!credential || typeof credential !== 'object') {
    return { status: 'signed-out', server, message: SIGN_IN_HINT }
  }
  const base = {
    kind: 'oauth',
    server,
    orgID: credential.orgID,
    orgName: credential.orgName,
    email: credential.email,
    accountID: credential.accountID,
  }
  if (credential.type === 'key' && typeof credential.key === 'string' && credential.key) {
    return { status: 'ok', kind: 'key', token: credential.key, server, orgID: credential.orgID, orgName: credential.orgName, email: credential.email }
  }
  if (credential.type !== 'oauth' || typeof credential.access !== 'string' || !credential.access) {
    return { status: 'signed-out', server, message: SIGN_IN_HINT }
  }
  const expires = typeof credential.expires === 'number' ? credential.expires : 0
  if (expires - now > REFRESH_MARGIN_MS) {
    return { status: 'ok', token: credential.access, ...base }
  }
  let token = null
  try {
    token = await spawn({ dataRoot: root, env, home })
  } catch {
    token = null
  }
  if (typeof token === 'string' && token) return { status: 'ok', token, ...base }
  if (expires > now) return { status: 'ok', token: credential.access, ...base }
  return { status: 'signed-out', server, message: EXPIRED_HINT }
}

function authHeaders(auth, orgID, extra = {}) {
  const headers = {
    authorization: `Bearer ${auth.token}`,
    accept: 'application/json',
    'user-agent': `dsh-opencode-console/${VERSION}`,
    'x-opencode-plugin': `dsh-opencode-console/${VERSION}`,
    ...extra,
  }
  if (auth.kind === 'oauth') {
    const org = orgID ?? auth.orgID
    if (org) headers['x-org-id'] = org
  }
  return headers
}

async function request(url, { headers, fetchImpl, timeoutMs = REQUEST_TIMEOUT_MS }) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    const response = await fetchImpl(url, { method: 'GET', headers, redirect: 'error', signal: controller.signal })
    const text = await response.text()
    let data = null
    if (text) {
      try {
        data = JSON.parse(text)
      } catch {
        data = null
      }
    }
    return { ok: response.ok, status: response.status, data, text }
  } catch (error) {
    const aborted = error?.name === 'AbortError'
    return { ok: false, status: 0, data: null, text: '', error: aborted ? 'timed out' : (error?.message ?? String(error)) }
  } finally {
    clearTimeout(timer)
  }
}

function finite(value) {
  return typeof value === 'number' && Number.isFinite(value) ? value : null
}

function inputModalities(value) {
  if (!Array.isArray(value)) return ['text']
  const result = []
  if (value.includes('text')) result.push('text')
  if (value.some((item) => typeof item === 'string' && item.startsWith('image'))) result.push('image')
  return result.length > 0 ? result : ['text']
}

function isUsableChatModel(model) {
  if (!model || typeof model !== 'object') return false
  if ((model.type ?? 'chat') !== 'chat') return false
  if (model.capabilities?.tools?.supported === false) return false
  const outputs = Array.isArray(model.modalities?.output) ? model.modalities.output : null
  if (outputs && !(outputs.includes('text') && !outputs.includes('audio'))) return false
  return true
}

function normalizeModel(modelId, model) {
  const inputPrice = finite(model?.cost?.text?.input?.price)
  const outputPrice = finite(model?.cost?.text?.output?.price)
  const free = inputPrice !== null && outputPrice !== null ? inputPrice === 0 && outputPrice === 0 : false
  const efforts = Array.isArray(model?.capabilities?.reasoning?.effort)
    ? model.capabilities.reasoning.effort.filter((effort) => typeof effort === 'string')
    : []
  return {
    id: typeof model?.id === 'string' ? model.id : modelId,
    name: typeof model?.name === 'string' ? model.name : modelId,
    contextWindow: finite(model?.limit?.context),
    maxTokens: finite(model?.limit?.output),
    input: inputModalities(model?.modalities?.input),
    reasoning: model?.capabilities?.reasoning?.supported === true,
    efforts,
    free,
    releaseDate: typeof model?.release_date === 'string' ? model.release_date : null,
  }
}

/** Normalize `/api/v1/models` into provider groups with usable chat models first. */
export function normalizeModels(document) {
  if (!document || typeof document !== 'object' || Array.isArray(document)) return []
  const rank = (id) => (id === 'opencode' ? 0 : id === 'opencode-go' ? 1 : 2)
  return Object.entries(document)
    .flatMap(([key, provider]) => {
      if (!provider || typeof provider !== 'object') return []
      const entries = provider.models && typeof provider.models === 'object' ? Object.entries(provider.models) : []
      const chat = []
      let other = 0
      for (const [modelId, model] of entries) {
        if (isUsableChatModel(model)) chat.push(normalizeModel(modelId, model))
        else other += 1
      }
      const id = typeof provider.id === 'string' && provider.id ? provider.id : key
      const name = typeof provider.name === 'string' && provider.name ? provider.name : id
      return [{ id, name, total: entries.length, chatCount: chat.length, otherCount: other, models: chat }]
    })
    .sort((a, b) => rank(a.id) - rank(b.id) || a.name.localeCompare(b.name))
}

/** Normalize `/api/policies/current-budgets`; non-arrays (403, outages) become none. */
export function normalizeBudgets(data) {
  if (!Array.isArray(data)) return []
  return data.map((budget) => ({
    id: String(budget?.ruleID ?? ''),
    limit: finite(budget?.limitDollars) ?? 0,
    spent: finite(budget?.spentDollars) ?? 0,
    scope: typeof budget?.scope === 'string' ? budget.scope : null,
    per: typeof budget?.per === 'string' ? budget.per : null,
    coverage: typeof budget?.coverage === 'string' ? budget.coverage : null,
    shared: budget?.shared === true,
    resetsAt: typeof budget?.resetsAt === 'string' ? budget.resetsAt : null,
    models: Array.isArray(budget?.models)
      ? budget.models.map((model) => ({
          provider: typeof model?.providerID === 'string' ? model.providerID : null,
          model: typeof model?.modelID === 'string' ? model.modelID : null,
          name: typeof model?.name === 'string' ? model.name : (typeof model?.modelID === 'string' ? model.modelID : ''),
          spent: finite(model?.spentDollars),
        }))
      : [],
  }))
}

function normalizeMeter(value) {
  if (!value || typeof value !== 'object' || typeof value.percent !== 'number' || !Number.isFinite(value.percent)) return null
  return {
    percent: value.percent,
    status: value.status === 'rate-limited' ? 'rate-limited' : 'ok',
    resetsAt: typeof value.resetsAt === 'string' ? value.resetsAt : null,
  }
}

/** Normalize `/zen/go/v1/usage`; a missing plan or a 403 is null. */
export function normalizeGoUsage(data) {
  const usage = data?.usage
  if (!usage || typeof usage !== 'object') return null
  const rolling = normalizeMeter(usage.rolling)
  const weekly = normalizeMeter(usage.weekly)
  const monthly = normalizeMeter(usage.monthly)
  if (!rolling && !weekly && !monthly) return null
  return { rolling, weekly, monthly }
}

/** Small RFC 4180 reader for the usage export CSV. */
export function parseCsv(text) {
  const source = String(text ?? '').replace(/^\uFEFF/, '')
  const rows = []
  let row = []
  let field = ''
  let quoted = false
  for (let index = 0; index < source.length; index += 1) {
    const char = source[index]
    if (quoted) {
      if (char === '"') {
        if (source[index + 1] === '"') {
          field += '"'
          index += 1
        } else {
          quoted = false
        }
      } else {
        field += char
      }
      continue
    }
    if (char === '"') quoted = true
    else if (char === ',') {
      row.push(field)
      field = ''
    } else if (char === '\n') {
      row.push(field)
      rows.push(row)
      row = []
      field = ''
    } else if (char !== '\r') field += char
  }
  if (field.length > 0 || row.length > 0) {
    row.push(field)
    rows.push(row)
  }
  return rows
}

/** Aggregate the usage export CSV into totals, daily spend, and top models. */
export function summarizeUsageCsv(text) {
  if (typeof text !== 'string' || text.trim() === '') return null
  const rows = parseCsv(text)
  if (rows.length < 2) return null
  const header = rows[0].map((value) => value.trim())
  const column = (name) => header.indexOf(name)
  const idx = {
    day: column('day'),
    provider: column('provider'),
    model: column('model'),
    requests: column('requests'),
    input: column('input_tokens'),
    output: column('output_tokens'),
    cacheRead: column('cache_read_tokens'),
    cost: column('cost_usd'),
  }
  if (idx.day < 0 || idx.cost < 0) return null
  const days = new Map()
  const models = new Map()
  let cost = 0
  let requests = 0
  let inputTokens = 0
  let outputTokens = 0
  let cacheReadTokens = 0
  for (const row of rows.slice(1)) {
    if (!row || row.length === 0) continue
    const day = (row[idx.day] ?? '').trim()
    if (!day || day === 'day') continue
    const rowCost = Number(row[idx.cost] ?? 0) || 0
    const rowRequests = Number(row[idx.requests] ?? 0) || 0
    const rowInput = idx.input >= 0 ? Number(row[idx.input] ?? 0) || 0 : 0
    const rowOutput = idx.output >= 0 ? Number(row[idx.output] ?? 0) || 0 : 0
    const rowCacheRead = idx.cacheRead >= 0 ? Number(row[idx.cacheRead] ?? 0) || 0 : 0
    cost += rowCost
    requests += rowRequests
    inputTokens += rowInput
    outputTokens += rowOutput
    cacheReadTokens += rowCacheRead
    const dayEntry = days.get(day) ?? { day, cost: 0, requests: 0 }
    dayEntry.cost += rowCost
    dayEntry.requests += rowRequests
    days.set(day, dayEntry)
    if (idx.provider >= 0 && idx.model >= 0) {
      const provider = (row[idx.provider] ?? '').trim()
      const model = (row[idx.model] ?? '').trim()
      const key = `${provider}/${model}`
      const modelEntry = models.get(key) ?? { provider, model, cost: 0, requests: 0 }
      modelEntry.cost += rowCost
      modelEntry.requests += rowRequests
      models.set(key, modelEntry)
    }
  }
  return {
    cost,
    requests,
    inputTokens,
    outputTokens,
    cacheReadTokens,
    days: [...days.values()].sort((a, b) => a.day.localeCompare(b.day)),
    models: [...models.values()].sort((a, b) => b.cost - a.cost || b.requests - a.requests).slice(0, 8),
  }
}

/**
 * The pi-ai provider route that exposes every active Console chat model under
 * one DSH group. `opencode` models keep their raw IDs; other Console providers
 * use `<provider>/<model>`, the same convention the official Console DSH
 * integration uses on its mixed-protocol route.
 */
const CONSOLE_THINKING_LEVELS = new Set(['off', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max'])

/**
 * Translate Console's per-model effort vocabulary into pi-ai's
 * `reasoningEfforts` map. Console spells "no thinking" as "none", while DSH
 * spells it "off" with an empty wire value so pi-ai sends the protocol's own
 * instruction; every other level already shares DSH's name. Unknown values are
 * ignored, and a model with only "none" declares nothing.
 */
export function consoleReasoningEfforts(efforts) {
  if (!Array.isArray(efforts)) return null
  const levels = {}
  for (const effort of efforts) {
    if (typeof effort !== 'string' || !effort) continue
    const level = effort === 'none' ? 'off' : effort
    if (!CONSOLE_THINKING_LEVELS.has(level)) continue
    levels[level] = level === 'off' ? null : effort
  }
  return Object.keys(levels).some((level) => level !== 'off') ? levels : null
}

const ROUTE_CACHE = 'dsh-opencode-console-route.json'

function sanitizeReasoningEfforts(value) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return null
  const levels = {}
  for (const [level, wire] of Object.entries(value)) {
    if (!CONSOLE_THINKING_LEVELS.has(level)) continue
    if (level === 'off') {
      if (wire === null) levels.off = null
      continue
    }
    if (typeof wire === 'string' && wire) levels[level] = wire
  }
  return Object.keys(levels).some((level) => level !== 'off') ? levels : null
}

function routeCachePath(env, home) {
  return path.join(consoleDataRoot(env, home), ROUTE_CACHE)
}

/** Read the last live route's per-model effort map for the boot-time seed. */
export function readConsoleRouteCache(env = process.env, home = env.HOME || os.homedir()) {
  try {
    const parsed = JSON.parse(readFileSync(routeCachePath(env, home), 'utf8'))
    return parsed && typeof parsed === 'object' ? parsed : null
  } catch {
    return null
  }
}

/**
 * Persist the live route's effort maps beside the Console store so the next
 * DSH boot can seed models with their levels before the first fetch finishes.
 * Best effort: the file contains no credentials or model data beyond efforts.
 */
export async function writeConsoleRouteCache(route, env = process.env, home = env.HOME || os.homedir()) {
  try {
    const models = {}
    for (const model of route?.models ?? []) {
      const efforts = sanitizeReasoningEfforts(model.reasoningEfforts)
      if (efforts !== null) models[model.id] = efforts
    }
    const dir = consoleDataRoot(env, home)
    await mkdir(dir, { recursive: true })
    await writeFile(routeCachePath(env, home), JSON.stringify({ version: 1, models }))
  } catch {
    // The cache only accelerates boot; losing it must never break the plugin.
  }
}

export function buildConsoleRoute(snapshot) {
  if (!snapshot || snapshot.status !== 'ok' || !Array.isArray(snapshot.providers)) return null
  let origin = 'https://opencode.ai'
  try {
    origin = new URL(snapshot.server).origin
  } catch {
    // Keep the default origin for a malformed server value.
  }
  const models = []
  const seen = new Set()
  for (const provider of snapshot.providers) {
    if (!provider || typeof provider.id !== 'string') continue
    for (const model of provider.models ?? []) {
      if (!model || typeof model.id !== 'string') continue
      const id = provider.id === 'opencode' ? model.id : `${provider.id}/${model.id}`
      if (seen.has(id)) continue
      seen.add(id)
      const entry = { id }
      if (typeof model.name === 'string' && model.name) entry.name = model.name
      if (typeof model.contextWindow === 'number') entry.contextWindow = model.contextWindow
      if (typeof model.maxTokens === 'number') entry.maxTokens = model.maxTokens
      if (Array.isArray(model.input) && model.input.length > 0) entry.input = model.input
      const reasoningEfforts = consoleReasoningEfforts(model.efforts)
      if (reasoningEfforts !== null) {
        entry.reasoningEfforts = reasoningEfforts
        // pi-ai only dispatches thinking levels as `output_config.effort` on
        // an adaptive-thinking Anthropic route; Console's gateway accepts it.
        entry.compat = { forceAdaptiveThinking: true }
      }
      models.push(entry)
    }
  }
  if (models.length === 0) return null
  return {
    displayName: 'OpenCode Console',
    api: 'anthropic-messages',
    baseURL: `${origin}/inference/anthropic`,
    apiKeyEnv: 'OPENCODE_CONSOLE_TOKEN',
    headers: { 'x-opencode-plugin': `dsh-opencode-console/${VERSION}` },
    models,
  }
}

/**
 * Seed the "OpenCode Console" route from the official CLI's last synced
 * manifest, so the selector has models from boot, before the first live
 * Console request finishes. The live snapshot replaces this profile later.
 */
export function seedConsoleRoute(env = process.env, home = env.HOME || os.homedir()) {
  try {
    const manifest = JSON.parse(readFileSync(path.join(consoleDataRoot(env, home), 'deepseek-harness.json'), 'utf8'))
    const routes = manifest?.routes
    if (!routes || typeof routes !== 'object' || Array.isArray(routes)) return null
    const cache = readConsoleRouteCache(env, home)
    const models = []
    const seen = new Set()
    let origin = 'https://opencode.ai'
    for (const [providerId, route] of Object.entries(routes)) {
      if (!route || typeof route !== 'object') continue
      if (typeof route.baseURL === 'string') {
        try {
          origin = new URL(route.baseURL).origin
        } catch {
          // Keep the default origin for a malformed route endpoint.
        }
      }
      for (const model of Array.isArray(route.models) ? route.models : []) {
        if (!model || typeof model.id !== 'string' || !model.id) continue
        const id = providerId === 'opencode' ? model.id : (model.id.startsWith(`${providerId}/`) ? model.id : `${providerId}/${model.id}`)
        if (seen.has(id)) continue
        seen.add(id)
        const entry = { id }
        if (typeof model.name === 'string' && model.name) entry.name = model.name
        if (typeof model.contextWindow === 'number') entry.contextWindow = model.contextWindow
        if (typeof model.maxTokens === 'number') entry.maxTokens = model.maxTokens
        if (Array.isArray(model.input) && model.input.length > 0) entry.input = model.input
        const cachedEfforts = sanitizeReasoningEfforts(cache?.models?.[id])
        if (cachedEfforts !== null) {
          entry.reasoningEfforts = cachedEfforts
          entry.compat = { forceAdaptiveThinking: true }
        }
        models.push(entry)
      }
    }
    if (models.length === 0) return null
    return {
      displayName: 'OpenCode Console',
      api: 'anthropic-messages',
      baseURL: `${origin}/inference/anthropic`,
      apiKeyEnv: 'OPENCODE_CONSOLE_TOKEN',
      headers: { 'x-opencode-plugin': `dsh-opencode-console/${VERSION}` },
      models,
    }
  } catch {
    return null
  }
}

function failureNote(label, result) {
  return result.status > 0 ? `${label} unavailable (HTTP ${result.status})` : `${label} unavailable (${result.error ?? 'network error'})`
}

/**
 * Read the workspace state from Console. Never throws: sign-in problems and
 * source failures become a JSON-able snapshot the panel can explain.
 */
export async function fetchConsoleSnapshot(options = {}) {
  const startedAt = typeof options.now === 'number' ? options.now : Date.now()
  const env = options.env ?? process.env
  const fetchImpl = options.fetchImpl ?? globalThis.fetch
  const ttlMs = clampTtl(options.ttlMs)
  const fail = (status, message, server) => ({ status, message, fetchedAt: Date.now(), server: server ?? null, ttlMs })
  if (typeof fetchImpl !== 'function') return fail('error', 'This Node runtime has no fetch(); OpenCode Console cannot be reached.')

  let auth
  try {
    auth = await resolveConsoleAuth({ ...options, env, now: startedAt })
  } catch (error) {
    return fail('error', `Could not read the OpenCode Console sign-in: ${error?.message ?? error}`)
  }
  if (auth.status === 'signed-out') return fail('signed-out', auth.message ?? SIGN_IN_HINT, auth.server)
  if (auth.status !== 'ok') return fail('error', auth.message ?? 'OpenCode Console sign-in failed.', auth.server)

  const server = auth.server
  const origin = new URL(server).origin
  const me = await request(`${server}/api/v2/me`, { headers: authHeaders(auth, null), fetchImpl })
  if (me.status === 401) return fail('signed-out', REJECTED_HINT, server)
  if (!me.ok || !me.data || typeof me.data !== 'object') {
    return fail('error', me.status > 0 ? `OpenCode Console answered HTTP ${me.status} for the workspace profile.` : `Could not reach OpenCode Console (${me.error ?? 'network error'}).`, server)
  }

  const workspaceId = me.data.workspace?.id ?? auth.orgID ?? null
  const workspaceName = me.data.workspace?.name ?? auth.orgName ?? null
  const email = me.data.credential?.user?.email ?? auth.email ?? null
  const role = me.data.effective_role ?? null
  const headersFor = (extra) => authHeaders(auth, workspaceId, extra)
  const get = (url, extra) => request(url, { headers: headersFor(extra), fetchImpl })
  const usageHeaders = { accept: 'text/csv, */*' }
  const goExtra = workspaceId ? { 'x-opencode-org-id': workspaceId } : {}

  const [modelsRes, budgetsRes, initialGoRes, usage7Res, usage30Res] = await Promise.all([
    get(`${server}/api/v1/models`),
    get(`${server}/api/policies/current-budgets`),
    get(`${origin}/zen/go/v1/usage`, goExtra),
    get(`${server}/api/v2/usage/export?range=7d`, usageHeaders),
    get(`${server}/api/v2/usage/export?range=30d`, usageHeaders),
  ])
  let goRes = initialGoRes
  if (goRes.status === 404) goRes = await get(`${origin}/inference/go/v1/usage`, goExtra)

  const warnings = []
  let providers = []
  if (modelsRes.ok && modelsRes.data) providers = normalizeModels(modelsRes.data)
  else warnings.push(failureNote('Models', modelsRes))

  let budgets = []
  if (budgetsRes.ok) budgets = normalizeBudgets(budgetsRes.data)
  else if (budgetsRes.status !== 403) warnings.push(failureNote('Budgets', budgetsRes))

  let go = null
  if (goRes.ok && goRes.data) go = normalizeGoUsage(goRes.data)
  else if (goRes.status !== 403 && goRes.status !== 404) warnings.push(failureNote('Go usage', goRes))

  const readSpend = (result, label) => {
    if (result.ok && result.text) return summarizeUsageCsv(result.text)
    if (result.status !== 403 && result.status !== 404) warnings.push(failureNote(label, result))
    return null
  }
  const range7d = readSpend(usage7Res, 'Usage export (7d)')
  const range30d = readSpend(usage30Res, 'Usage export (30d)')
  const availability = {
    models: modelsRes.ok && modelsRes.data ? 'ok' : 'unavailable',
    budgets: budgetsRes.ok ? 'ok' : budgetsRes.status === 403 ? 'denied' : 'unavailable',
    go: goRes.ok && go ? 'ok' : (goRes.status === 403 || goRes.status === 404 || goRes.ok) ? 'none' : 'unavailable',
    usage7d: usage7Res.ok ? 'ok' : usage7Res.status === 403 ? 'denied' : 'unavailable',
    usage30d: usage30Res.ok ? 'ok' : usage30Res.status === 403 ? 'denied' : 'unavailable',
  }

  return {
    status: 'ok',
    fetchedAt: Date.now(),
    ttlMs,
    server,
    auth: { kind: auth.kind, email },
    workspace: { id: workspaceId, name: workspaceName, role },
    providers,
    go,
    budgets,
    spend: { range7d, range30d },
    usageUrl: workspaceId ? `${server}/${workspaceId}/activity/overview` : `${server}/`,
    availability,
    balance: {
      available: false,
      note: 'The Console API does not expose the prepaid credit balance; open Console Billing to see it.',
    },
    warnings,
  }
}
