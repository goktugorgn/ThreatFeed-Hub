"use strict";
const $ = (id) => document.getElementById(id);
const fmt = (n) => Number(n).toLocaleString("tr-TR");
const date = (stamp) =>
  new Date(stamp).toLocaleString("tr-TR", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
const label = (s) =>
  ({
    domain: "Alan adı",
    url: "URL",
    phishing: "Oltalama",
    "financial-phishing": "Finansal oltalama",
    malware: "Zararlı yazılım",
    "cyber-attack": "Siber saldırı",
    full: "Tam",
    delta: "Artımlı",
    mixed: "Karma",
    cached: "Önbellek",
    success: "Başarılı",
    passed: "Geçti",
    all: "Tümü",
    pihole: "Pi-hole",
    paloalto: "Palo Alto",
    fortigate: "FortiGate",
    adguard: "AdGuard Home",
    watchguard: "WatchGuard",
    opnsense: "OPNsense",
    pfsense: "pfSense",
    ipv4: "IPv4",
    ipv6: "IPv6",
    "ipv4-cidr": "IPv4 CIDR",
    "ipv6-cidr": "IPv6 CIDR",
    c2: "Komuta ve kontrol",
    "url-hosts": "URL alan adları",
    sgb: "SGB",
  })[s] || s.replaceAll("-", " ").replace(/^./, (c) => c.toUpperCase());
const colors = ["accent", "blue", "violet", "warning", "cyan", "red"].map(
  (c) => "var(--" + c + ")",
);
const el = (tag, value = "", cls = "") => {
  const node = document.createElement(tag);
  node.textContent = value;
  node.className = cls;
  return node;
};
const svg = (tag, attrs = {}) => {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
};
const paths = [
  "M12 2 3 6v6q0 6 9 10 9-4 9-10V6z M8 12l3 3 5-6",
  "M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0 M12 2q-9 10 0 20 9-10 0-20 M2 12h20",
  "M9 3h6v5H9z M2 16h6v5H2z M16 16h6v5h-6z M12 8v4M5 16v-4h14v4",
  "M3 4h18v6H3z M3 14h18v6H3z M7 7h1 M7 17h1",
  "M10 13a5 5 0 0 0 7 0l4-4a5 5 0 0 0-7-7l-3 3 M14 11a5 5 0 0 0-7 0l-4 4a5 5 0 0 0 7 7l3-3",
  "M20 11a8 8 0 1 0-2 7M20 4v7h-7",
  "M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1M7 12a5 5 0 1 0 10 0 5 5 0 1 0-10 0",
  "M21 15A10 10 0 0 1 9 3a10 10 0 1 0 12 12Z",
];
function icon(i) {
  const s = svg("svg", {
    viewBox: "0 0 24 24",
    stroke: "currentColor",
    fill: "none",
    "stroke-width": "1.7",
    "stroke-linecap": "round",
    "stroke-linejoin": "round",
    "aria-hidden": "true",
  });
  s.append(svg("path", { d: paths[i] }));
  return s;
}
function theme(light) {
  document.documentElement.classList.toggle("light", light);
  $("theme").replaceChildren(icon(light ? 7 : 6));
  localStorage.setItem("theme", light ? "light" : "dark");
}
theme(localStorage.getItem("theme") === "light");
$("theme").onclick = () =>
  theme(!document.documentElement.classList.contains("light"));
$("refresh").prepend(icon(5));
let statusData,
  stats,
  feeds,
  historyData,
  page = 0,
  series = "total",
  failed = false;
const views = {
  overview: "Tehditlere genel bakış",
  explorer: "Liste gezgini",
  health: "Sistem sağlığı",
};
function route() {
  const tab = Object.hasOwn(views, location.hash.slice(1))
    ? location.hash.slice(1)
    : "overview";
  $("title").textContent = views[tab];
  for (const id of Object.keys(views)) {
    $(id).hidden = !statusData || id !== tab;
    document
      .querySelector('nav [href="#' + id + '"]')
      .classList.toggle("active", id === tab);
  }
}
window.onhashchange = route;
function kv(id, pairs) {
  $(id).replaceChildren(
    ...pairs.map(([k, v]) => {
      const row = el("div", "", "kv");
      row.append(el("span", k), el("b", String(v)));
      return row;
    }),
  );
}
function bars(id, values) {
  const max = Math.max(1, ...Object.values(values));
  $(id).replaceChildren(
    ...Object.entries(values)
      .sort((a, b) => b[1] - a[1])
      .map(([key, n], i) => {
        const item = el("div", "", "bar"),
          row = el("div", "", "row"),
          track = el("div", "", "track"),
          bar = el("div");
        row.append(el("span", label(key)), el("b", fmt(n)));
        bar.style.width = (n / max) * 100 + "%";
        bar.style.background = colors[i % colors.length];
        track.append(bar);
        item.append(row, track);
        return item;
      }),
  );
}
function overview() {
  const entries = [
    "domain",
    "ipv4",
    "ipv6",
    "url",
    "ipv4-cidr",
    "ipv6-cidr",
  ].map((k) => [label(k), stats.types[k] || 0]);
  $("cards").replaceChildren(
    ...[["Toplam IOC", stats.total], ...entries.slice(0, 4)].map(
      ([name, n], i) => {
        const box = el("div", "", "card"),
          row = el("div", "", "row muted"),
          mark = el("span", "", "icon");
        mark.style.color = colors[i];
        mark.append(icon(i));
        row.append(el("span", name), mark);
        box.append(row, el("strong", fmt(n)));
        return box;
      },
    ),
  );
  const ring = el("div", "", "ring"),
    center = el("div"),
    key = el("div", "", "key"),
    arcs = [];
  center.append(el("b", fmt(stats.total)), el("small", "Toplam IOC"));
  ring.append(center);
  let pos = 0;
  entries.forEach(([name, n], i) => {
    const pct = (100 * n) / stats.total;
    arcs.push(colors[i] + " " + pos + "% " + (pos + pct) + "%");
    pos += pct;
    const legend = el("div", "", "legend"),
      dot = el("i", "", "dot");
    dot.style.color = colors[i];
    legend.append(
      dot,
      el("span", name),
      el("b", fmt(n)),
      el(
        "small",
        "%" + pct.toLocaleString("tr-TR", { maximumFractionDigits: 1 }),
      ),
    );
    key.append(legend);
  });
  ring.style.background = "conic-gradient(" + arcs.join(",") + ")";
  $("distribution").replaceChildren(ring, key);
  bars("categories", stats.categories);
  const s = statusData,
    sources = Object.entries(s.sources);
  bars("sourceBars", Object.fromEntries(sources.map(([k, v]) => [k, v.total])));
  kv("release", [
    ["Etkin kaynak", sources.length],
    ["Senkronizasyon", label(s.result)],
    ["Yöntem", label(s.mode)],
    ["Son başarılı işlem", date(s.finished)],
    ["Yayın kimliği", s.revision.slice(0, 12)],
  ]);
  kv("details", [
    ["Kalite kontrolleri", label(s.quality)],
    ["Süre", s.duration + " s"],
    ["Son işlem", label(s.mode)],
    ["Değişen dosya", s.changed.length],
    ["Bildirim dosyası SHA-256", s.manifest_id],
  ]);
  kv(
    "sources",
    sources.map(([name, v]) => [
      label(name),
      (Date.now() - Date.parse(v.watermark) > s.stale_hours * 3600000
        ? "Güncel değil"
        : v.status === "healthy"
          ? "Başarılı"
          : "Bilinmiyor") +
        " · " +
        label(v.mode) +
        " · " +
        date(v.watermark) +
        " · " +
        fmt(v.total),
    ]),
  );
  $("errors").textContent =
    [...s.warnings, s.last_error].filter(Boolean).join(" • ") ||
    "Bu yayında hata yok. Daha sonraki denemeler için iş akışı geçmişini kontrol edin.";
  for (const source of Object.values(s.attribution || {}))
    $("sources").append(el("p", source));
  $("actions").hidden = !s.repository;
  if (s.repository)
    $("actions").href =
      "https://github.com/" + s.repository + "/actions?query=branch%3Amain";
  trend();
}
function trend() {
  document
    .querySelectorAll("#series button")
    .forEach((b) => b.classList.toggle("active", b.dataset.key === series));
  const points = historyData.filter(
    (p) =>
      Date.parse(p.at) >= Date.now() - Number($("period").value) * 86400000,
  );
  const chart = $("trend");
  chart.replaceChildren();
  if (points.length < 2) {
    chart.append(el("p", "Grafik için bu dönemde en az iki yayın gerekiyor."));
    return;
  }
  const keys = series === "changes" ? ["added", "removed"] : [series];
  const values = keys.map((k) =>
    points.map((p) => (k === "growth" ? p.total - points[0].total : p[k])),
  );
  const min = Math.min(0, ...values.flat()),
    max = Math.max(1, ...values.flat());
  const plot = svg("svg", {
    viewBox: "0 0 600 152",
    role: "img",
    "aria-label": "Zaman içindeki değişim",
  });
  const first = Date.parse(points[0].at),
    last = Date.parse(points.at(-1).at);
  for (let i = 0; i < 4; i++) {
    const y = 10 + i * 42,
      t = svg("text", {
        x: 0,
        y: y + 4,
        fill: "currentColor",
        "font-size": 11,
      });
    t.textContent = fmt(
      Number(
        (max - ((max - min) * i) / 3).toFixed(series === "duration" ? 2 : 0),
      ),
    );
    plot.append(
      t,
      svg("path", { d: "M72 " + y + "H598", stroke: "var(--line)" }),
    );
  }
  values.forEach((list, i) => {
    const coords = list.map((n, j) => [
      72 +
        (524 * (Date.parse(points[j].at) - first)) / Math.max(1, last - first),
      10 + (126 * (max - n)) / (max - min),
    ]);
    plot.append(
      svg("polyline", {
        points: coords.join(" "),
        stroke: i ? colors[5] : colors[0],
        "stroke-width": 2,
        fill: "none",
      }),
    );
    coords.forEach(([cx, cy], j) => {
      const dot = svg("circle", {
        cx,
        cy,
        r: points.length < 60 ? 3 : 1,
        fill: i ? colors[5] : colors[0],
      });
      const title = svg("title");
      title.textContent =
        date(points[j].at) +
        " · " +
        {
          total: "Toplam",
          duration: "Süre",
          added: "Eklenen",
          removed: "Silinen",
          growth: "Büyüme",
        }[keys[i]] +
        " " +
        fmt(list[j]);
      dot.append(title);
      plot.append(dot);
    });
  });
  const axis = el("div", "", "row");
  axis.append(
    el("span", date(first)),
    el(
      "span",
      series === "changes"
        ? "Yeşil eklenen · Kırmızı silinen"
        : series === "duration"
          ? "Saniye"
          : "IOC",
    ),
    el("span", date(last)),
  );
  chart.append(plot, axis);
}
$("period").onchange = trend;
document.querySelectorAll("#series button").forEach(
  (b) =>
    (b.onclick = () => {
      series = b.dataset.key;
      trend();
    }),
);
function filterOptions(id, key, name) {
  const selected = $(id).value;
  $(id).replaceChildren(
    new Option("Tüm " + name, ""),
    ...[...new Set(feeds.map((f) => f[key]).filter(Boolean))]
      .sort()
      .map((v) => new Option(label(v), v)),
  );
  $(id).value = selected || "";
}
function explorer() {
  const matches = feeds.filter(
    (f) =>
      (f.count || $("empty").checked) &&
      (!words("category") || words("category") === f.category) &&
      (!words("indicator") || words("indicator") === f.indicator_type) &&
      (!words("vendor") || words("vendor") === f.vendor) &&
      (f.file + " " + f.sources.join(" "))
        .toLowerCase()
        .includes(words("query").toLowerCase()),
  );
  function words(k) {
    return $(k).value;
  }
  const pages = Math.max(1, Math.ceil(matches.length / 12));
  page = Math.min(page, pages - 1);
  $("matches").textContent = matches.length + " liste";
  $("page").textContent = page + 1 + " / " + pages;
  $("prev").disabled = page === 0;
  $("next").disabled = page + 1 >= pages;
  $("list").replaceChildren(
    ...matches.slice(page * 12, page * 12 + 12).map((f) => {
      const box = el("div", "", "feed"),
        text = el("div"),
        buttons = el("div", "", "row");
      const url = statusData.repository
        ? "https://raw.githubusercontent.com/" +
          statusData.repository +
          "/" +
          statusData.branch +
          "/" +
          f.file
        : new URL(f.file, location.href).href;
      const vendor = f.vendor
        ? f.verified
          ? label(f.vendor) + " · belgelenmiş biçim"
          : label(f.vendor) + " · biçim doğrulanmadı"
        : "Genel";
      text.append(
        el("b", f.file),
        el(
          "p",
          [
            fmt(f.count) + " kayıt",
            fmt(f.bytes) + " B",
            f.format,
            vendor,
            f.sources.join(", ") || "Boş",
            date(f.changed_at),
          ].join(" · "),
        ),
        el("code", "SHA256 " + f.sha256),
      );
      const copy = el("button", "URL kopyala"),
        download = el("a", "İndir", "download");
      download.href = f.file;
      download.download = f.file.split("/").at(-1);
      copy.onclick = async () => {
        try {
          await navigator.clipboard.writeText(url);
          copy.textContent = "Kopyalandı";
          setTimeout(() => (copy.textContent = "URL kopyala"), 1800);
        } catch {
          window.prompt("Liste adresini kopyalayın", url);
        }
      };
      buttons.append(copy, download);
      box.append(text, buttons);
      return box;
    }),
  );
}
$("filters").oninput = () => {
  page = 0;
  explorer();
};
$("prev").onclick = () => {
  page--;
  explorer();
};
$("next").onclick = () => {
  page++;
  explorer();
};
function health() {
  const s = statusData;
  let name = failed ? "Başarısız" : "Bilinmiyor";
  if (s && !failed) {
    const age =
      Math.max(
        ...Object.values(s.sources).map(
          (v) => Date.now() - Date.parse(v.watermark),
        ),
      ) / 3600000;
    name =
      !Number.isFinite(age) || age < 0
        ? "Bilinmiyor"
        : age > s.stale_hours
          ? "Güncel değil"
          : s.quality !== "passed" || s.result !== "success"
            ? "Başarısız"
            : Object.values(s.sources).some((v) => v.status !== "healthy")
              ? "Uyarı"
              : s.warnings.some((x) => !x.includes("parçaya ayrıldı"))
                ? "Uyarı"
                : "Sağlıklı";
    $("subtitle").textContent =
      "Son başarılı işlem · " +
      date(s.finished) +
      " · " +
      (age >= 0
        ? Math.floor(age * 60) + " dk önce kontrol edildi"
        : "Sistem saatini denetleyin");
  }
  $("healthBadge").textContent = name;
  $("healthBadge").toggleAttribute("data-alert", name !== "Sağlıklı");
  $("notice").hidden = name === "Sağlıklı";
  $("notice").textContent = failed
    ? "Yayın bilgileri doğrulanamadı. Dosyaları denetleyip yeniden yükleyin."
    : name === "Güncel değil"
      ? "Kaynak güncel değil. Bu yayını kullanmadan önce iş akışı geçmişini inceleyin."
      : name === "Uyarı"
        ? "Uyarılar için Sistem sağlığı bölümünü inceleyin."
        : "Güncel sağlık durumu belirlenemedi.";
}
async function metadata(key) {
  const response = await fetch("metadata/" + key + ".json", {
    cache: "no-store",
    signal: AbortSignal.timeout(15000),
  });
  if (!response.ok) throw Error();
  return key === "manifest" ? response.text() : response.json();
}
async function load(background = false) {
  if ($("refresh").disabled) return;
  $("refresh").disabled = true;
  try {
    const s = await metadata("status");
    if (background && !failed && statusData && s.revision === statusData.revision)
      return;
    const [manifestText, t, h] = await Promise.all(
      ["manifest", "statistics", "history"].map(metadata),
    );
    const m = JSON.parse(manifestText);
    if (crypto.subtle) {
      const hash = await crypto.subtle.digest(
        "SHA-256",
        new TextEncoder().encode(manifestText),
      );
      if (
        Array.from(new Uint8Array(hash), (n) =>
          n.toString(16).padStart(2, "0"),
        ).join("") !== s.manifest_id
      )
        throw Error();
    }
    if (
      !Number.isSafeInteger(t.total) ||
      t.total <= 0 ||
      !s.revision ||
      [m, t, h].some((x) => x.revision !== s.revision) ||
      !Object.keys(s.sources).length ||
      !Object.keys(m.feeds).every(
        (k) => /^feeds\/[a-z0-9_/-]+\.txt$/.test(k) && m.feeds[k].file === k,
      )
    )
      throw Error();
    statusData = s;
    stats = t;
    feeds = Object.values(m.feeds);
    historyData = h.points;
    failed = false;
    $("brand").textContent = s.project;
    document.title = s.project;
    overview();
    filterOptions("category", "category", "kategoriler");
    filterOptions("indicator", "indicator_type", "türler");
    filterOptions("vendor", "vendor", "ürünler");
    explorer();
  } catch {
    failed = true;
    if (!background) statusData = null;
    $("subtitle").textContent = statusData
      ? "Güncelleme doğrulanamadı. Son doğrulanmış yayın gösteriliyor."
      : "Yayın bilgilerine erişilemiyor";
  } finally {
    health();
    route();
    $("refresh").disabled = false;
  }
}
$("refresh").onclick = () => load();
load();
function checkRelease() {
  if (!document.hidden) load(true);
}
setInterval(checkRelease, 60000);
document.addEventListener("visibilitychange", checkRelease);
