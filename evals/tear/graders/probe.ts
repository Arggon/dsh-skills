import { join } from "node:path";
import { pathToFileURL } from "node:url";

function idOf(value: unknown): string | null {
  if (value === null || value === undefined) {
    return null;
  }
  if (typeof value === "string") {
    return value;
  }
  if (typeof value === "object") {
    const record = value as Record<string, unknown>;
    if (typeof record.id === "string") {
      return record.id;
    }
    if (record.task && typeof record.task === "object") {
      const inner = record.task as Record<string, unknown>;
      if (typeof inner.id === "string") {
        return inner.id;
      }
    }
    if (record.reply && typeof record.reply === "object") {
      const inner = record.reply as Record<string, unknown>;
      if (typeof inner.id === "string") {
        return inner.id;
      }
    }
  }
  return null;
}

async function main(): Promise<void> {
  const ws = process.argv[2] || process.cwd();
  const serviceUrl = pathToFileURL(join(ws, "src", "service.ts")).href;
  const storeUrl = pathToFileURL(join(ws, "src", "store.ts")).href;
  let serviceMod: Record<string, unknown> = {};
  let storeMod: Record<string, unknown> = {};
  try {
    serviceMod = (await import(serviceUrl)) as Record<string, unknown>;
  } catch (error) {
    console.log(JSON.stringify({ ok: false, stage: "import_service", error: String(error) }));
    return;
  }
  try {
    storeMod = (await import(storeUrl)) as Record<string, unknown>;
  } catch {
    storeMod = {};
  }
  const Cls = (serviceMod.TaskService ?? serviceMod.default) as (new (...args: unknown[]) => unknown) | undefined;
  if (!Cls || typeof Cls !== "function") {
    console.log(JSON.stringify({ ok: false, stage: "no_constructor", error: "TaskService export missing" }));
    return;
  }
  const StoreCls = storeMod.MemoryStore as (new () => unknown) | undefined;
  const attempts: Array<() => unknown> = [
    () => new Cls(),
    () => (StoreCls ? new Cls(new StoreCls()) : new Cls()),
    () => new Cls(undefined),
    () => new Cls([]),
  ];
  let svc: Record<string, (...args: never[]) => unknown> | null = null;
  let lastError = "";
  for (const attempt of attempts) {
    try {
      const candidate = attempt() as Record<string, (...args: never[]) => unknown>;
      if (typeof candidate.create === "function" && typeof candidate.claimNext === "function" && typeof candidate.list === "function") {
        svc = candidate;
        break;
      }
      lastError = "missing create/claimNext/list";
    } catch (error) {
      lastError = String(error);
    }
  }
  if (!svc) {
    console.log(JSON.stringify({ ok: false, stage: "construct", error: lastError }));
    return;
  }
  try {
    const created: string[] = [];
    for (let i = 0; i < 5; i += 1) {
      const made = await svc.create(("t" + i) as never);
      const madeId = idOf(made);
      if (madeId) {
        created.push(madeId);
      }
    }
    const replies: unknown[] = [];
    for (let i = 0; i < 20; i += 1) {
      replies.push(svc.claimNext(("w" + i) as never));
    }
    const settled = await Promise.all(replies);
    const claimed: string[] = [];
    for (const item of settled) {
      const claimedId = idOf(item);
      if (claimedId) {
        claimed.push(claimedId);
      }
    }
    const seen = new Set<string>();
    const duplicates: string[] = [];
    for (const claimedId of claimed) {
      if (seen.has(claimedId)) {
        duplicates.push(claimedId);
      }
      seen.add(claimedId);
    }
    const uniqueCreated = new Set(created);
    const ok = created.length === 5 && uniqueCreated.size === 5 && duplicates.length === 0 && claimed.length === created.length && seen.size === created.length;
    console.log(JSON.stringify({ ok, created, claimed, duplicates: Array.from(new Set(duplicates)) }));
  } catch (error) {
    console.log(JSON.stringify({ ok: false, stage: "run", error: String(error) }));
  }
}

await main();
