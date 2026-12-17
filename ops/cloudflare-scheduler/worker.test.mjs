import assert from "node:assert/strict";
import test from "node:test";

import { dispatchPublication } from "./worker.mjs";

test("dispatches an automatic live publication on main", async () => {
  let request;
  await dispatchPublication({ GITHUB_TOKEN: "unit-test-token" }, async (url, init) => {
    request = { url, init };
    return { ok: true, status: 204 };
  });

  assert.equal(
    request.url,
    "https://api.github.com/repos/goktugorgn/ThreatFeed-Hub/actions/workflows/sync.yml/dispatches",
  );
  assert.equal(request.init.method, "POST");
  assert.equal(request.init.headers.Authorization, "Bearer unit-test-token");
  assert.deepEqual(JSON.parse(request.init.body), {
    ref: "main",
    inputs: { mode: "auto", dry_run: false, approve_volume: false },
  });
});

test("fails explicitly when the GitHub token is missing", async () => {
  await assert.rejects(
    dispatchPublication({}, async () => {
      throw new Error("fetch should not be called");
    }),
    /GITHUB_TOKEN is not configured/,
  );
});

test("fails explicitly when GitHub rejects the dispatch", async () => {
  await assert.rejects(
    dispatchPublication({ GITHUB_TOKEN: "unit-test-token" }, async () => ({
      ok: false,
      status: 403,
    })),
    /HTTP 403/,
  );
});
