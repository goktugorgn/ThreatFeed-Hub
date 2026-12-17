const WORKFLOW_DISPATCH_URL =
  "https://api.github.com/repos/goktugorgn/ThreatFeed-Hub/actions/workflows/sync.yml/dispatches";

export async function dispatchPublication(env, fetcher = fetch) {
  if (!env.GITHUB_TOKEN) {
    throw new Error("Required secret GITHUB_TOKEN is not configured");
  }

  const response = await fetcher(WORKFLOW_DISPATCH_URL, {
    method: "POST",
    headers: {
      Accept: "application/vnd.github+json",
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      "Content-Type": "application/json",
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: JSON.stringify({
      ref: "main",
      inputs: {
        mode: "auto",
        dry_run: false,
        approve_volume: false,
      },
    }),
  });

  if (!response.ok) {
    throw new Error(`GitHub workflow dispatch failed with HTTP ${response.status}`);
  }

  console.log("Requested automatic ThreatFeed Hub publication");
}

export default {
  async scheduled(_controller, env) {
    await dispatchPublication(env);
  },
};
