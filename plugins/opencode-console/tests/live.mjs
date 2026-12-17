// Live check against the signed-in OpenCode Console workspace. Prints a
// sanitized summary (no token, no email) for evidence.
// Run: node plugins/opencode-console/tests/live.mjs
import { fetchConsoleSnapshot } from '../lib.js'

const snapshot = await fetchConsoleSnapshot()

if (snapshot.status !== 'ok') {
  console.log(JSON.stringify({ status: snapshot.status, message: snapshot.message, server: snapshot.server }, null, 2))
  process.exitCode = 1
} else {
  const summary = {
    status: snapshot.status,
    server: snapshot.server,
    authKind: snapshot.auth?.kind,
    workspace: snapshot.workspace,
    providers: snapshot.providers.map((provider) => ({
      id: provider.id,
      name: provider.name,
      total: provider.total,
      chatCount: provider.chatCount,
      otherCount: provider.otherCount,
      models: provider.models.map((model) => ({
        id: model.id,
        name: model.name,
        contextWindow: model.contextWindow,
        maxTokens: model.maxTokens,
        input: model.input,
        reasoning: model.reasoning,
        efforts: model.efforts,
        free: model.free,
      })),
    })),
    go: snapshot.go,
    budgets: snapshot.budgets,
    spend: {
      range7d: snapshot.spend.range7d
        ? { cost: snapshot.spend.range7d.cost, requests: snapshot.spend.range7d.requests, days: snapshot.spend.range7d.days.length, models: snapshot.spend.range7d.models.length }
        : null,
      range30d: snapshot.spend.range30d
        ? { cost: snapshot.spend.range30d.cost, requests: snapshot.spend.range30d.requests, days: snapshot.spend.range30d.days.length, models: snapshot.spend.range30d.models.length }
        : null,
    },
    usageUrl: snapshot.usageUrl,
    balance: snapshot.balance,
    warnings: snapshot.warnings,
  }
  console.log(JSON.stringify(summary, null, 2))
}
