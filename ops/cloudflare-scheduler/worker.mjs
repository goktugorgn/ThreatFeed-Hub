const REPO = "https://api.github.com/repos/goktugorgn/ThreatFeed-Hub";
const WORKFLOW = REPO + "/actions/workflows/sync.yml";
const MINUTE = 60_000;

// Bu ön kontrol yalnızca gereksiz çağrıları azaltır. Kesin karar, ortak
// Actions kilidi alındıktan sonra publish.py ve sync.choose tarafından verilir.
function fresh(status, now) {
  const sources = Object.values(status?.sources ?? {});
  return status?.result === "success" && status.quality === "passed" &&
    sources.length > 0 && sources.every(source => {
      const watermark = Date.parse(source?.watermark);
      const full = Date.parse(source?.full);
      return source?.status === "healthy" && full <= watermark && watermark <= now &&
        now - watermark < 55 * MINUTE && now - full < 24 * 60 * MINUTE;
    });
}

export async function dispatchPublication(env, fetcher = fetch, now = Date.now()) {
  if (!env.GITHUB_TOKEN) throw new Error("GITHUB_TOKEN is not configured");

  async function github(url, method = "GET", body) {
    const headers = {
      "User-Agent": "threatfeed-hub-scheduler",
      "X-GitHub-Api-Version": "2022-11-28",
      Accept: "application/vnd.github+json",
    };
    if (url.startsWith(REPO + "/actions/")) {
      headers.Authorization = "Bearer " + env.GITHUB_TOKEN;
    } else {
      // Genel metadata isteğine Actions anahtarını ekleme.
      headers.Accept = "application/vnd.github.raw+json";
    }
    if (body) headers["Content-Type"] = "application/json";
    // Workers yalnızca manual ve follow kabul eder. 3xx yanıtları aşağıda reddedilir.
    const response = await fetcher(url, {
      method, headers, body, redirect: "manual", signal: AbortSignal.timeout(15000),
    });
    if (!response.ok) throw new Error(`GitHub ${method} HTTP ${response.status}`);
    if (method === "GET") return response.json();
  }

  const metadata = [
    "https://raw.githubusercontent.com/goktugorgn/ThreatFeed-Hub/feeds/metadata/status.json",
    REPO + "/contents/metadata/status.json?ref=feeds",
  ];
  for (const url of metadata) {
    try {
      if (fresh(await github(url), now)) return "fresh";
      break;
    } catch {
      console.warn("Yayın bilgisi okunamadı", new URL(url).hostname);
    }
  }

  const runs = await github(REPO + "/actions/runs?branch=main&per_page=100");
  if (!Array.isArray(runs?.workflow_runs)) throw new Error("Invalid workflow response");
  const publishing = [".github/workflows/hourly.yml", ".github/workflows/sync.yml"];
  if (runs.workflow_runs.some(run =>
    run.status !== "completed" && (!run.path || publishing.includes(run.path))
  )) return "busy";

  await github(WORKFLOW + "/dispatches", "POST", JSON.stringify({
    ref: "main",
    inputs: { fallback: true, mode: "auto", dry_run: false, approve_volume: false },
  }));
  return "dispatched";
}

export default {
  async scheduled(_controller, env) {
    console.log("ThreatFeed Hub", await dispatchPublication(env));
  },
};
