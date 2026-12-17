/**
 * OpenCode Console usage companion for DeepSeek Harness.
 *
 * The official @opencode/console CLI plugin owns the Console sign-in,
 * workspace models, policies, MCP servers, skills, and instructions. This
 * plugin reads the same sign-in and exposes what that integration omits: Go
 * usage meters, budget policies, usage spend, and the active model list, as
 * a Host Remote consumed by a native Web UI panel.
 */
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { buildConsoleRoute, clampTtl, fetchConsoleSnapshot, seedConsoleRoute, writeConsoleRouteCache } from './lib.js'

let CordisService = null
let bindTypertRemote = null

// The bundle is linked into the profile without its own node_modules, and
// DSH packages resolve from the installation root. Walk the same anchors the
// repository's other bundle uses instead of assuming the package is visible.
async function loadDshModule(specifier, installDir) {
  const anchorFiles = []
  if (installDir) {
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
      return await import(pathToFileURL(resolved).href)
    } catch {
      // Try the next anchor.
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
} catch {
  CordisService = null
  bindTypertRemote = null
}

const SERVICE = 'opencodeConsoleUsage'
const ROUTE = 'opencode-console'
const REMOTE_METHODS = ['snapshot', 'refresh']

function markRemoteMethods(cls) {
  if (!cls) return
  Object.defineProperty(cls.prototype, '@deepseek-ai/dsh-typert-protocol/remote-methods', {
    configurable: true,
    enumerable: false,
    writable: false,
    value: Object.freeze({
      version: 1,
      methods: Object.freeze(REMOTE_METHODS.map((method) => Object.freeze({
        method,
        invocation: Object.freeze({ kind: 'direct' }),
      }))),
    }),
  })
}

let UsageService = null
if (CordisService && bindTypertRemote) {
  UsageService = class OpenCodeConsoleUsageService extends CordisService {
    static inject = []

    constructor(ctx) {
      super(ctx, SERVICE)
      this.typertRemote = bindTypertRemote(this, SERVICE)
      const config = ctx.__opencodeConsoleConfig && typeof ctx.__opencodeConsoleConfig === 'object'
        ? ctx.__opencodeConsoleConfig
        : {}
      this.ttlMs = clampTtl(config.refreshIntervalMs)
      this.onSnapshot = typeof config.onSnapshot === 'function' ? config.onSnapshot : null
      this.cached = null
      this.cachedAt = 0
      this.inflight = null
      // Own properties: the gateway's traced service view does not surface
      // prototype methods, which would make the Remote method unavailable.
      for (const method of REMOTE_METHODS) {
        Object.defineProperty(this, method, {
          configurable: true,
          enumerable: true,
          writable: true,
          value: this[method],
        })
      }
      // Warm the cache and register the Console model route at startup; the
      // Web UI then sees it without waiting for the first poll.
      void this.load().catch(() => undefined)
    }

    async load() {
      if (this.inflight) return this.inflight
      this.inflight = fetchConsoleSnapshot({ ttlMs: this.ttlMs })
        .then((snapshot) => {
          this.cached = snapshot
          this.cachedAt = Date.now()
          if (this.onSnapshot !== null) {
            try {
              this.onSnapshot(snapshot)
            } catch {
              // A route registration failure must not break the usage snapshot.
            }
          }
          return snapshot
        })
        .catch((error) => {
          this.cached = {
            status: 'error',
            message: `OpenCode Console snapshot failed: ${error?.message ?? error}`,
            fetchedAt: Date.now(),
            server: null,
            ttlMs: this.ttlMs,
          }
          this.cachedAt = Date.now()
          return this.cached
        })
        .finally(() => {
          this.inflight = null
        })
      return this.inflight
    }

    async snapshot() {
      if (!this.cached || Date.now() - this.cachedAt > this.ttlMs) await this.load()
      return { json: JSON.stringify(this.cached) }
    }

    async refresh() {
      if (this.inflight) await this.inflight
      else await this.load()
      return { json: JSON.stringify(this.cached) }
    }
  }
  markRemoteMethods(UsageService)
}

export const name = 'opencode-console-panel'

export function apply(ctx, config = {}) {
  if (!UsageService) {
    ctx.logger?.warn?.('[opencode-console] DSH Cordis services are unavailable; the usage panel is disabled.')
    return
  }
  if (ctx.get(SERVICE)) return
  let registration = null
  let registeredProfile = ''
  const announce = () => {
    try {
      ctx.emit('llm/models-updated', ROUTE)
    } catch {
      // The route change itself is still announced through llm/adapters-updated.
    }
  }
  // Additive: the official integration keeps owning `opencode` and
  // `opencode-go`; this route surfaces the same active Console models under
  // one "OpenCode Console" selector group through the shared pi-ai adapter,
  // so the isolated Console credential, request headers, and policies stay
  // the ones the official plugin installed.
  const syncRoute = (snapshot) => {
    const providers = ctx.get('piAiProviders')
    if (!providers || typeof providers.register !== 'function') return
    const profile = buildConsoleRoute(snapshot)
    if (profile === null) return
    void writeConsoleRouteCache(profile).catch(() => undefined)
    const json = JSON.stringify(profile)
    try {
      if (registration === null) {
        registration = providers.register(ROUTE, profile)
        registeredProfile = json
        announce()
      } else if (json !== registeredProfile) {
        registration.replace(profile)
        registeredProfile = json
        announce()
      }
    } catch (error) {
      ctx.logger?.warn?.(`[opencode-console] couldn't register the Console model route: ${error?.message ?? error}`)
    }
  }
  // Seed the route synchronously from the CLI manifest so the model selector
  // can offer it from boot; the first live snapshot replaces the seed.
  try {
    const providers = ctx.get('piAiProviders')
    const seed = seedConsoleRoute()
    if (registration === null && seed !== null && providers && typeof providers.register === 'function') {
      registration = providers.register(ROUTE, seed)
      registeredProfile = JSON.stringify(seed)
      announce()
    }
  } catch (error) {
    ctx.logger?.warn?.(`[opencode-console] couldn't seed the Console model route: ${error?.message ?? error}`)
  }
  try {
    ctx.__opencodeConsoleConfig = { refreshIntervalMs: config.refreshIntervalMs, onSnapshot: syncRoute }
  } catch {
    // A read-only context falls back to the default interval.
  }
  try {
    const started = ctx.plugin(UsageService)
    if (started && typeof started.catch === 'function') {
      void started.catch((error) => {
        ctx.logger?.warn?.(`[opencode-console] usage service failed to start: ${error?.message ?? error}`)
      })
    }
  } catch (error) {
    ctx.logger?.warn?.(`[opencode-console] usage service failed to start: ${error?.message ?? error}`)
  }
}
