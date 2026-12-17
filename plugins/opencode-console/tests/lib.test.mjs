// Pure data-layer tests: credential resolution, Console response
// normalization, CSV aggregation, and snapshot assembly with a fake Console.
// Run: node --test plugins/opencode-console/tests/lib.test.mjs
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'

import {
  buildConsoleRoute,
  clampTtl,
  consoleDataRoot,
  consoleReasoningEfforts,
  fetchConsoleSnapshot,
  normalizeBudgets,
  normalizeGoUsage,
  normalizeModels,
  normalizeServer,
  parseCliTokenOutput,
  parseCsv,
  resolveConsoleAuth,
  seedConsoleRoute,
  summarizeUsageCsv,
  VERSION,
  writeConsoleRouteCache,
} from '../lib.js'

const TMP_BASE = path.join(import.meta.dirname, '.tmp')

async function withHome(run) {
  await mkdir(TMP_BASE, { recursive: true })
  const home = await mkdtemp(path.join(TMP_BASE, 'home-'))
  try {
    await run(home)
  } finally {
    await rm(home, { recursive: true, force: true })
  }
}

function writeCredential(home, credential) {
  const dir = path.join(home, '.local', 'share', 'opencode-console')
  return mkdir(dir, { recursive: true }).then(() => writeFile(path.join(dir, 'credential.json'), JSON.stringify(credential)))
}

function reply(status, body, contentType = 'application/json') {
  const text = typeof body === 'string' ? body : JSON.stringify(body)
  return {
    ok: status >= 200 && status < 300,
    status,
    async text() {
      return text
    },
    headers: { get: () => contentType },
  }
}

const MODELS = {
  opencode: {
    id: 'opencode',
    name: 'Default / OpenCode',
    models: {
      'claude-paid': {
        type: 'chat',
        id: 'claude-paid',
        name: 'Claude Paid',
        capabilities: { tools: { supported: true }, reasoning: { supported: true, effort: ['none', 'low', 'high', 'turbo'] } },
        modalities: { input: ['text', 'image/png'], output: ['text'] },
        limit: { context: 200000, output: 64000 },
        cost: { text: { input: { price: 3 }, output: { price: 15 } } },
        release_date: '2026-01-01',
      },
      'free-chat': {
        type: 'chat',
        id: 'free-chat',
        name: 'Free Chat',
        capabilities: { tools: { supported: true } },
        modalities: { input: ['text'], output: ['text'] },
        limit: { context: 1000000, output: 32000 },
        cost: { text: { input: { price: 0 }, output: { price: 0 } } },
        release_date: '2026-02-01',
      },
      'image-model': { type: 'image', id: 'image-model' },
      'no-tools': { type: 'chat', id: 'no-tools', capabilities: { tools: { supported: false } } },
    },
  },
  'opencode-go': {
    id: 'opencode-go',
    name: 'OpenCode Go',
    models: {
      'glm-5.3': {
        type: 'chat',
        id: 'glm-5.3',
        name: 'GLM-5.3',
        capabilities: { tools: { supported: true }, reasoning: { supported: true, effort: ['high'] } },
        modalities: { input: ['text'], output: ['text'] },
        limit: { context: 1000000, output: 131072 },
        cost: { text: { input: { price: 1.4 }, output: { price: 4.4 } } },
        release_date: '2026-08-14',
      },
    },
  },
  'console-openai': {
    id: 'console-openai',
    name: 'Acme / OpenAI',
    models: {
      'gpt-x': {
        type: 'chat',
        id: 'gpt-x',
        name: 'GPT X',
        capabilities: { tools: { supported: true } },
        modalities: { input: ['text'], output: ['text'] },
        limit: { context: 128000, output: 16000 },
      },
    },
  },
}

const BUDGETS = [
  {
    ruleID: 'budget-1',
    limitDollars: 50,
    spentDollars: 12.5,
    scope: 'each',
    per: 'set',
    coverage: 'all',
    models: [{ providerID: 'opencode-go', modelID: 'glm-5.3', name: 'GLM-5.3', spentDollars: 2 }],
    vendors: [{ id: 'vendor-1', name: 'Vendor' }],
    picked: false,
    shared: false,
    resetsAt: '2027-01-01T00:00:00.000Z',
  },
]

const GO_USAGE = {
  usage: {
    rolling: { status: 'ok', percent: 1, resetsAt: '2026-12-17T22:00:00.000Z' },
    weekly: { status: 'rate-limited', percent: 100, resetsAt: '2026-12-21T00:00:00.000Z' },
    monthly: { status: 'ok', percent: 48, resetsAt: '2027-01-11T00:00:00.000Z' },
  },
}

const USAGE_CSV = [
  'day,user_type,user_id,user_name,provider,model,requests,input_tokens,output_tokens,cache_read_tokens,cache_write_5m_tokens,cache_write_1h_tokens,cost_micro_cents,cost_usd',
  '2026-12-17,member,u1,a@example.com,opencode-go,deepseek-v4.1-flash,209,1296902,158235,20185600,0,0,35003301,0.35003301',
  '2026-12-16,member,u1,a@example.com,opencode-go,muse-ember-1.1,7137,15116108,4357307,508384156,0,0,359995343,3.59995343',
  '2026-12-16,member,u1,a@example.com,opencode,free-chat,10,1000,200,0,0,0,0,0',
].join('\r\n')

test('normalizeServer accepts https and localhost http only', () => {
  assert.equal(normalizeServer('https://opencode.ai/console/'), 'https://opencode.ai/console')
  assert.equal(normalizeServer('https://opencode.ai/console/prefix/'), 'https://opencode.ai/console/prefix')
  assert.equal(normalizeServer('http://localhost:4000/console/'), 'http://localhost:4000/console')
  assert.equal(normalizeServer('http://example.com/console'), 'https://opencode.ai/console')
  assert.equal(normalizeServer('not a url'), 'https://opencode.ai/console')
  assert.equal(normalizeServer(undefined), 'https://opencode.ai/console')
})

test('consoleDataRoot follows XDG_DATA_HOME and HOME', () => {
  assert.equal(consoleDataRoot({ HOME: '/home/tester' }, '/home/tester'), '/home/tester/.local/share/opencode-console')
  assert.equal(consoleDataRoot({ HOME: '/home/tester', XDG_DATA_HOME: '/data' }, '/home/tester'), '/data/opencode-console')
})

test('clampTtl keeps a bounded refresh interval', () => {
  assert.equal(clampTtl(undefined), 60000)
  assert.equal(clampTtl(1000), 5000)
  assert.equal(clampTtl(9999999), 600000)
  assert.equal(clampTtl(30000), 30000)
})

test('parseCliTokenOutput handles JSON and plain token output', () => {
  assert.equal(parseCliTokenOutput('{"access_token":"st_abc","expires_in":10}'), 'st_abc')
  assert.equal(parseCliTokenOutput('{"access":"token-1"}'), 'token-1')
  assert.equal(parseCliTokenOutput('st_plain_token\n'), 'st_plain_token')
  assert.equal(parseCliTokenOutput(''), null)
  assert.equal(parseCliTokenOutput('{"nope":true}'), null)
})

test('resolveConsoleAuth prefers OPENCODE_API_KEY', async () => {
  const auth = await resolveConsoleAuth({ env: { OPENCODE_API_KEY: ' oc_sk_test ', HOME: '/nonexistent' }, home: '/nonexistent' })
  assert.equal(auth.status, 'ok')
  assert.equal(auth.kind, 'key')
  assert.equal(auth.token, 'oc_sk_test')
})

test('resolveConsoleAuth reads a fresh OAuth sign-in without spawning', async () => {
  await withHome(async (home) => {
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://opencode.ai/console',
      access: 'st_fresh',
      refresh: 'r',
      expires: Date.now() + 3600_000,
      orgID: 'wrk_1',
      email: 'user@example.com',
    })
    let spawned = 0
    const auth = await resolveConsoleAuth({
      env: { HOME: home },
      home,
      spawn: async () => {
        spawned += 1
        return 'should-not-run'
      },
    })
    assert.equal(auth.status, 'ok')
    assert.equal(auth.token, 'st_fresh')
    assert.equal(auth.orgID, 'wrk_1')
    assert.equal(spawned, 0)
  })
})

test('resolveConsoleAuth refreshes a near-expiry sign-in through the CLI', async () => {
  await withHome(async (home) => {
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://opencode.ai/console',
      access: 'st_old',
      refresh: 'r',
      expires: Date.now() + 60_000,
      orgID: 'wrk_1',
    })
    const auth = await resolveConsoleAuth({
      env: { HOME: home },
      home,
      spawn: async () => 'st_refreshed',
    })
    assert.equal(auth.status, 'ok')
    assert.equal(auth.token, 'st_refreshed')
  })
})

test('resolveConsoleAuth reports signed out when missing or expired', async () => {
  await withHome(async (home) => {
    const missing = await resolveConsoleAuth({ env: { HOME: home }, home })
    assert.equal(missing.status, 'signed-out')
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://opencode.ai/console',
      access: 'st_expired',
      refresh: 'r',
      expires: Date.now() - 1000,
      orgID: 'wrk_1',
    })
    const expired = await resolveConsoleAuth({ env: { HOME: home }, home, spawn: async () => null })
    assert.equal(expired.status, 'signed-out')
  })
})

test('normalizeModels groups providers, keeps usable chat models, and counts the rest', () => {
  const providers = normalizeModels(MODELS)
  assert.deepEqual(providers.map((provider) => provider.id), ['opencode', 'opencode-go', 'console-openai'])
  const opencode = providers[0]
  assert.equal(opencode.total, 4)
  assert.equal(opencode.chatCount, 2)
  assert.equal(opencode.otherCount, 2)
  assert.deepEqual(opencode.models.map((model) => model.id), ['claude-paid', 'free-chat'])

  const paid = opencode.models[0]
  assert.equal(paid.name, 'Claude Paid')
  assert.equal(paid.contextWindow, 200000)
  assert.equal(paid.maxTokens, 64000)
  assert.deepEqual(paid.input, ['text', 'image'])
  assert.equal(paid.reasoning, true)
  assert.deepEqual(paid.efforts, ['none', 'low', 'high', 'turbo'])
  assert.equal(paid.free, false)

  const free = opencode.models[1]
  assert.equal(free.free, true)
  assert.equal(providers[2].models[0].free, false)
  assert.deepEqual(normalizeModels({}), [])
  assert.deepEqual(normalizeModels(null), [])
})

test('normalizeBudgets maps the OpenCode Console budget shape', () => {
  const budgets = normalizeBudgets(BUDGETS)
  assert.equal(budgets.length, 1)
  assert.deepEqual(budgets[0], {
    id: 'budget-1',
    limit: 50,
    spent: 12.5,
    scope: 'each',
    per: 'set',
    coverage: 'all',
    shared: false,
    resetsAt: '2027-01-01T00:00:00.000Z',
    models: [{ provider: 'opencode-go', model: 'glm-5.3', name: 'GLM-5.3', spent: 2 }],
  })
  assert.deepEqual(normalizeBudgets({ error: 'forbidden' }), [])
})

test('normalizeGoUsage maps meters and treats missing usage as null', () => {
  const go = normalizeGoUsage(GO_USAGE)
  assert.equal(go.rolling.percent, 1)
  assert.equal(go.weekly.status, 'rate-limited')
  assert.equal(go.monthly.status, 'ok')
  assert.equal(normalizeGoUsage({}), null)
  assert.equal(normalizeGoUsage({ usage: {} }), null)
})

test('parseCsv handles quoted fields, CRLF, and a BOM', () => {
  const rows = parseCsv('\uFEFFa,b\r\n"x, y","say ""hi"""\r\n')
  assert.deepEqual(rows, [
    ['a', 'b'],
    ['x, y', 'say "hi"'],
  ])
})

test('summarizeUsageCsv aggregates totals, days, and top models', () => {
  const spend = summarizeUsageCsv(USAGE_CSV)
  assert.ok(spend)
  assert.ok(Math.abs(spend.cost - 3.94998644) < 1e-9)
  assert.equal(spend.requests, 209 + 7137 + 10)
  assert.deepEqual(spend.days.map((day) => day.day), ['2026-12-16', '2026-12-17'])
  assert.equal(spend.days[0].requests, 7147)
  assert.equal(spend.models[0].model, 'muse-ember-1.1')
  assert.equal(summarizeUsageCsv(''), null)
  assert.equal(summarizeUsageCsv('day,provider\r\n2026-12-17,opencode\r\n'), null)
})

test('fetchConsoleSnapshot assembles a sign-in snapshot from the verified endpoints', async () => {
  await withHome(async (home) => {
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://console.test/console',
      access: 'st_live',
      refresh: 'r',
      expires: Date.now() + 3600_000,
      orgID: 'wrk_1',
      orgName: 'Default',
      email: 'user@example.com',
    })
    const calls = []
    const fetchImpl = async (url, init) => {
      calls.push({ url: String(url), headers: init.headers })
      const parsed = new URL(url)
      if (parsed.pathname.endsWith('/api/v2/me')) {
        return reply(200, {
          workspace: { id: 'wrk_1', name: 'Default' },
          credential: { kind: 'session', user: { email: 'user@example.com' } },
          effective_role: 'owner',
        })
      }
      if (parsed.pathname.endsWith('/api/v1/models')) return reply(200, MODELS)
      if (parsed.pathname.endsWith('/api/policies/current-budgets')) return reply(200, BUDGETS)
      if (parsed.pathname === '/zen/go/v1/usage') return reply(200, GO_USAGE)
      if (parsed.pathname.endsWith('/api/v2/usage/export')) return reply(200, USAGE_CSV, 'text/csv')
      return reply(404, { error: 'not found' })
    }

    const snapshot = await fetchConsoleSnapshot({
      env: { HOME: home },
      home,
      fetchImpl,
      now: Date.now(),
    })

    assert.equal(snapshot.status, 'ok')
    assert.equal(snapshot.workspace.id, 'wrk_1')
    assert.equal(snapshot.workspace.name, 'Default')
    assert.equal(snapshot.workspace.role, 'owner')
    assert.equal(snapshot.auth.kind, 'oauth')
    assert.equal(snapshot.providers.length, 3)
    assert.equal(snapshot.go.monthly.percent, 48)
    assert.equal(snapshot.budgets[0].id, 'budget-1')
    assert.ok(snapshot.spend.range7d)
    assert.ok(snapshot.spend.range30d)
    assert.equal(snapshot.balance.available, false)
    assert.equal(snapshot.usageUrl, 'https://console.test/console/wrk_1/activity/overview')
    assert.deepEqual(snapshot.availability, {
      models: 'ok',
      budgets: 'ok',
      go: 'ok',
      usage7d: 'ok',
      usage30d: 'ok',
    })
    assert.deepEqual(snapshot.warnings, [])

    assert.equal(calls.length, 6)
    for (const call of calls) {
      assert.equal(call.headers.authorization, 'Bearer st_live')
      assert.equal(call.headers['x-org-id'], 'wrk_1')
    }
    const goCall = calls.find((call) => call.url.endsWith('/zen/go/v1/usage'))
    assert.equal(goCall.headers['x-opencode-org-id'], 'wrk_1')
    const ranges = calls
      .filter((call) => call.url.includes('/usage/export'))
      .map((call) => new URL(call.url).searchParams.get('range'))
      .sort()
    assert.deepEqual(ranges, ['30d', '7d'])
  })
})

test('fetchConsoleSnapshot tolerates member-forbidden sources without failing', async () => {
  await withHome(async (home) => {
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://console.test/console',
      access: 'st_member',
      refresh: 'r',
      expires: Date.now() + 3600_000,
      orgID: 'wrk_1',
    })
    const fetchImpl = async (url) => {
      const parsed = new URL(url)
      if (parsed.pathname.endsWith('/api/v2/me')) {
        return reply(200, { workspace: { id: 'wrk_1', name: 'Default' }, effective_role: 'member' })
      }
      if (parsed.pathname.endsWith('/api/v1/models')) return reply(200, MODELS)
      return reply(403, { _tag: 'Forbidden' })
    }
    const snapshot = await fetchConsoleSnapshot({ env: { HOME: home }, home, fetchImpl })
    assert.equal(snapshot.status, 'ok')
    assert.equal(snapshot.providers.length, 3)
    assert.equal(snapshot.go, null)
    assert.deepEqual(snapshot.budgets, [])
    assert.equal(snapshot.spend.range7d, null)
    assert.equal(snapshot.availability.budgets, 'denied')
    assert.equal(snapshot.availability.go, 'none')
    assert.equal(snapshot.availability.usage7d, 'denied')
    assert.deepEqual(snapshot.warnings, [])
  })
})

test('fetchConsoleSnapshot reports signed out for a missing or rejected sign-in', async () => {
  await withHome(async (home) => {
    const missing = await fetchConsoleSnapshot({ env: { HOME: home }, home, fetchImpl: async () => reply(500, {}) })
    assert.equal(missing.status, 'signed-out')
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://console.test/console',
      access: 'st_stale',
      refresh: 'r',
      expires: Date.now() + 3600_000,
      orgID: 'wrk_1',
    })
    const rejected = await fetchConsoleSnapshot({
      env: { HOME: home },
      home,
      fetchImpl: async () => reply(401, { _tag: 'Unauthorized' }),
    })
    assert.equal(rejected.status, 'signed-out')
  })
})

test('fetchConsoleSnapshot surfaces partial source failures as warnings', async () => {
  await withHome(async (home) => {
    await writeCredential(home, {
      type: 'oauth',
      server: 'https://console.test/console',
      access: 'st_live',
      refresh: 'r',
      expires: Date.now() + 3600_000,
      orgID: 'wrk_1',
    })
    const fetchImpl = async (url) => {
      const parsed = new URL(url)
      if (parsed.pathname.endsWith('/api/v2/me')) {
        return reply(200, { workspace: { id: 'wrk_1', name: 'Default' }, effective_role: 'owner' })
      }
      if (parsed.pathname.endsWith('/api/v1/models')) return reply(500, { error: 'boom' })
      if (parsed.pathname.endsWith('/api/policies/current-budgets')) return reply(200, [])
      if (parsed.pathname === '/zen/go/v1/usage') return reply(500, { error: 'boom' })
      return reply(200, 'day,provider,model,requests,input_tokens,output_tokens,cache_read_tokens,cost_usd\r\n', 'text/csv')
    }
    const snapshot = await fetchConsoleSnapshot({ env: { HOME: home }, home, fetchImpl })
    assert.equal(snapshot.status, 'ok')
    assert.deepEqual(snapshot.providers, [])
    assert.ok(snapshot.warnings.some((warning) => warning.startsWith('Models')))
    assert.ok(snapshot.warnings.some((warning) => warning.startsWith('Go usage')))
    assert.equal(snapshot.availability.models, 'unavailable')
    assert.equal(snapshot.availability.go, 'unavailable')
  })
})

test('buildConsoleRoute exposes active Console chat models under one selector route', () => {
  const snapshot = {
    status: 'ok',
    server: 'https://console.test/console',
    providers: normalizeModels(MODELS),
  }
  const route = buildConsoleRoute(snapshot)
  assert.equal(route.displayName, 'OpenCode Console')
  assert.equal(route.api, 'anthropic-messages')
  assert.equal(route.baseURL, 'https://console.test/inference/anthropic')
  assert.equal(route.apiKeyEnv, 'OPENCODE_CONSOLE_TOKEN')
  assert.equal(route.headers['x-opencode-plugin'], `dsh-opencode-console/${VERSION}`)
  assert.deepEqual(route.models.map((model) => model.id), [
    'claude-paid',
    'free-chat',
    'opencode-go/glm-5.3',
    'console-openai/gpt-x',
  ])
  const free = route.models.find((model) => model.id === 'free-chat')
  assert.equal(free.name, 'Free Chat')
  assert.equal(free.contextWindow, 1000000)
  assert.equal(free.maxTokens, 32000)
  assert.deepEqual(free.input, ['text'])
  assert.equal(free.reasoningEfforts, undefined)
  assert.equal(free.compat, undefined)
  const paid = route.models.find((model) => model.id === 'claude-paid')
  assert.deepEqual(paid.reasoningEfforts, { off: null, low: 'low', high: 'high' })
  assert.deepEqual(paid.compat, { forceAdaptiveThinking: true })
  const glm = route.models.find((model) => model.id === 'opencode-go/glm-5.3')
  assert.deepEqual(glm.reasoningEfforts, { high: 'high' })
  assert.equal(buildConsoleRoute({ status: 'signed-out' }), null)
  assert.equal(buildConsoleRoute({ status: 'ok', server: 'https://console.test/console', providers: [] }), null)
})

test('consoleReasoningEfforts maps Console effort names onto DSH levels', () => {
  assert.deepEqual(consoleReasoningEfforts(['minimal', 'low', 'medium', 'high', 'xhigh', 'max']), {
    minimal: 'minimal', low: 'low', medium: 'medium', high: 'high', xhigh: 'xhigh', max: 'max',
  })
  assert.deepEqual(consoleReasoningEfforts(['none', 'high', 'off', 'bogus']), { off: null, high: 'high' })
  assert.equal(consoleReasoningEfforts(['none']), null)
  assert.equal(consoleReasoningEfforts([]), null)
  assert.equal(consoleReasoningEfforts(undefined), null)
})

test('seedConsoleRoute rebuilds the selector route from the official CLI manifest', async () => {
  await withHome(async (home) => {
    const dir = path.join(home, '.local', 'share', 'opencode-console')
    await mkdir(dir, { recursive: true })
    await writeFile(path.join(dir, 'deepseek-harness.json'), JSON.stringify({
      routes: {
        opencode: {
          baseURL: 'https://console.test/inference/anthropic',
          models: [{ id: 'm1', name: 'M1', contextWindow: 10, maxTokens: 5, input: ['text'] }],
        },
        'opencode-go': {
          baseURL: 'https://console.test/inference/anthropic',
          models: [{ id: 'opencode-go/g1', name: 'G1' }],
        },
        'console-acme': {
          baseURL: 'https://console.test/inference/custom/x',
          models: [{ id: 'raw', name: 'Raw' }],
        },
      },
    }))
    await writeFile(path.join(dir, 'dsh-opencode-console-route.json'), JSON.stringify({
      version: 1,
      models: {
        m1: { low: 'low', high: 'high' },
        'opencode-go/g1': { off: null, high: 'high' },
      },
    }))
    const route = seedConsoleRoute({ HOME: home }, home)
    assert.equal(route.displayName, 'OpenCode Console')
    assert.equal(route.baseURL, 'https://console.test/inference/anthropic')
    assert.equal(route.apiKeyEnv, 'OPENCODE_CONSOLE_TOKEN')
    assert.deepEqual(route.models.map((model) => model.id), ['m1', 'opencode-go/g1', 'console-acme/raw'])
    assert.equal(route.models[0].contextWindow, 10)
    assert.equal(route.models[0].maxTokens, 5)
    assert.deepEqual(route.models[0].input, ['text'])
    assert.deepEqual(route.models[0].reasoningEfforts, { low: 'low', high: 'high' })
    assert.deepEqual(route.models[0].compat, { forceAdaptiveThinking: true })
    assert.deepEqual(route.models[1].reasoningEfforts, { off: null, high: 'high' })
    assert.equal(route.models[2].reasoningEfforts, undefined)
  })
  assert.equal(seedConsoleRoute({ HOME: '/nonexistent' }, '/nonexistent'), null)
})

test('writeConsoleRouteCache stores only models with reasoning efforts', async () => {
  await withHome(async (home) => {
    const route = buildConsoleRoute({
      status: 'ok',
      server: 'https://console.test/console',
      providers: normalizeModels(MODELS),
    })
    await writeConsoleRouteCache(route, { HOME: home }, home)
    const cached = JSON.parse(await readFile(
      path.join(home, '.local', 'share', 'opencode-console', 'dsh-opencode-console-route.json'),
      'utf8',
    ))
    assert.equal(cached.version, 1)
    assert.deepEqual(cached.models['claude-paid'], { off: null, low: 'low', high: 'high' })
    assert.deepEqual(cached.models['opencode-go/glm-5.3'], { high: 'high' })
    assert.equal(cached.models['free-chat'], undefined)
    assert.equal(cached.models['console-openai/gpt-x'], undefined)
  })
})
