import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { dispatchPublication } from "./worker.mjs";

const env = { GITHUB_TOKEN: "unit-test-token" };
const now = Date.parse("2026-12-17T12:37:00Z");
const ago = minutes => new Date(now - minutes * 60_000).toISOString();
const source = { status: "healthy", watermark: ago(1), full: ago(90) };
const fresh = { result: "success", quality: "passed", sources: { sgb: source } };
const stale = { ...fresh, sources: { sgb: { ...source, watermark: ago(55) } } };
const ok = data => ({ ok: true, json: async () => data });

async function check(status, runs, expected, postStatus = 204) {
  const calls = [];
  const result = await dispatchPublication(env, async (url, init) => {
    calls.push(init.method);
    assert.equal(init.redirect, "manual");
    assert.ok(init.headers["User-Agent"]);
    if (url.endsWith("/contents/metadata/status.json?ref=feeds") ||
        url === "https://raw.githubusercontent.com/goktugorgn/ThreatFeed-Hub/feeds/metadata/status.json") {
      assert.equal(init.headers.Authorization, undefined);
      return status === null ? { ok: false, status: 503 } : ok(status);
    }
    assert.equal(init.headers.Authorization, "Bearer unit-test-token");
    const workflow = "https://api.github.com/repos/goktugorgn/ThreatFeed-Hub/actions/workflows/sync.yml";
    if (init.method === "GET") {
      assert.equal(url, "https://api.github.com/repos/goktugorgn/ThreatFeed-Hub/actions/runs?branch=main&per_page=100");
      return ok({ workflow_runs: runs });
    }
    assert.equal(url, workflow + "/dispatches");
    assert.deepEqual(JSON.parse(init.body), {
      ref: "main",
      inputs: { fallback: true, mode: "auto", dry_run: false, approve_volume: false },
    });
    return { ok: postStatus < 300, status: postStatus };
  }, now);
  assert.equal(result, expected);
  if (status === null) assert.equal(calls.shift(), "GET");
  assert.deepEqual(calls, {
    fresh: ["GET"], busy: ["GET", "GET"], dispatched: ["GET", "GET", "POST"],
  }[expected]);
}

test("sağlıklı yayın için Actions çağrısı yapılmaz", async () => {
  await check(fresh, [], "fresh");
  await check({ ...fresh, sources: { sgb: { ...source, watermark: ago(54) } } }, [], "fresh");
});

test("RAW hatasında genel API ile güncel yayın doğrulanır, anahtar taşınmaz", async () => {
  const hosts = [];
  const result = await dispatchPublication(env, async (url, init) => {
    hosts.push(new URL(url).hostname);
    assert.equal(init.headers.Authorization, undefined);
    if (hosts.length === 1) return new Response(null, { status: 503 });
    return Response.json(fresh);
  }, now);
  assert.deepEqual(hosts, ["raw.githubusercontent.com", "api.github.com"]);
  assert.equal(result, "fresh");
});

test("kuyruktaki veya süren işin yerine yedek başlatılmaz", async () => {
  for (const status of ["queued", "waiting", "in_progress", "pending", "requested"]) {
    for (const path of [".github/workflows/hourly.yml", ".github/workflows/sync.yml", undefined]) {
      await check(stale, [{ status: "completed" }, { status, path }], "busy");
    }
  }
  await check(stale, [{ path: ".github/workflows/ci.yml", status: "in_progress" }], "dispatched");
});

test("kaçan veya başarısız işte, 55 dakika dolunca bir kez tetikler", async () => {
  await check(stale, [], "dispatched");
  await check(stale, [{ status: "completed", conclusion: "failure" }], "dispatched", 200);
});

test("eksik bilgi, eski ikinci kaynak ve günlük uzlaştırma Actions'a bırakılır", async () => {
  for (const status of [null, {}, { ...fresh, sources: {} }, { ...fresh, quality: "failed" },
    { ...fresh, sources: { sgb: source, other: stale.sources.sgb } },
    { ...fresh, sources: { sgb: { ...source, watermark: ago(-1) } } },
    { ...fresh, sources: { sgb: { ...source, full: ago(1440) } } }]) {
    await check(status, [], "dispatched");
  }
});

test("yetki veya iş listesi hatasında ikinci istekle yayını zorlamaz", async () => {
  await assert.rejects(dispatchPublication({}), /GITHUB_TOKEN is not configured/);
  await assert.rejects(check(stale, undefined, "dispatched"), /Invalid workflow response/);
  await assert.rejects(check(stale, [], "dispatched", 403), /POST HTTP 403/);
  await assert.rejects(dispatchPublication(env, async () => ({ ok: false, status: 401 })), /GET HTTP 401/);
});

test("Workers yönlendirmeyi izlemez ve 3xx yanıtını başarılı saymaz", async () => {
  for (const method of ["GET", "POST"]) {
    const methods = [];
    await assert.rejects(dispatchPublication(env, async (url, init) => {
      const request = new Request(url, init);
      assert.equal(request.redirect, "manual");
      assert.equal(new URL(request.url).hostname, methods.length ? "api.github.com" : "raw.githubusercontent.com");
      methods.push(request.method);
      if (methods.length === 1) return Response.json(stale);
      if (request.method === method) return Response.redirect("https://example.invalid/", 307);
      return Response.json({ workflow_runs: [] });
    }, now), new RegExp(`GitHub ${method} HTTP 307`));
    assert.deepEqual(methods, method === "GET" ? ["GET", "GET"] : ["GET", "GET", "POST"]);
  }
});

test("ön kontrol süreleri ve cron üretim ayarlarıyla uyumlu", () => {
  const settings = readFileSync(new URL("../../config/settings.toml", import.meta.url), "utf8");
  assert.match(settings, /^interval_minutes = 55$/m);
  assert.match(settings, /^full_hours = 24$/m);
  const config = JSON.parse(readFileSync(new URL("./wrangler.jsonc", import.meta.url), "utf8"));
  assert.deepEqual(config.triggers.crons, ["30 * * * *"]);
  const hourly = readFileSync(new URL("../../.github/workflows/hourly.yml", import.meta.url), "utf8");
  assert.match(hourly, /cron: '0 \* \* \* \*'/);
  assert.ok(hourly.includes("uses: ./.github/workflows/sync.yml"));
});
