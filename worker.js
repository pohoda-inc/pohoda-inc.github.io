// GitHub Pages と同じ URL の形を再現する。ファイルが見つからなかったときだけ呼ばれる。
//   /dir/  -> dir/index.html   /about -> about.html   /dir -> 301 /dir/
// それでも無ければ Pohoda の 404 ページを状態 404 で返す。
// pohoda-site と pohoda-legal で同じファイル。法務側には 404.html が無いので本体のものを借りる。
// 移した古いページ（0秒で移動する HTML の代わりに 301 で転送する。2026-11-24）。
const MOVED = {
  "/%23apps": "https://pohoda.jp/#apps", // Instagram のプロフィールのリンクが # を %23 にしたとき
  "/glidwell-story.html": "https://pohoda.jp/glidwell.html#screens-detail",
  "/graph-story.html": "https://pohoda.jp/graph.html#screens-detail",
  "/journal/bukken-hikaku-houhou.html": "https://yane.pohoda.jp/guide/bukken-hikaku-houhou",
  "/journal/chintai-naiken-checklist.html": "https://yane.pohoda.jp/guide/chintai-naiken-checklist",
  "/journal/chintai-shoki-hiyou.html": "https://yane.pohoda.jp/guide/chintai-shoki-hiyou",
  "/journal/chuko-mansion-souba.html": "https://yane.pohoda.jp/guide/chuko-mansion-souba",
  "/journal/gakku-shirabekata.html": "https://yane.pohoda.jp/guide/gakku-shirabekata",
  "/journal/hazardmap-mikata-bukken.html": "https://yane.pohoda.jp/guide/hazardmap-mikata-bukken",
  "/journal/jibun-bunseki-yarikata.html": "https://insight.pohoda.jp/guide/jibun-bunseki-yarikata",
  "/journal/jiko-bunseki-tsuzukanai-riyu.html": "https://insight.pohoda.jp/guide/jiko-bunseki-tsuzukanai-riyu",
  "/journal/jiko-rikai-fukameru.html": "https://insight.pohoda.jp/guide/jiko-rikai-fukameru",
  "/journal/juyo-jiko-setsumei-suigai.html": "https://yane.pohoda.jp/guide/juyo-jiko-setsumei-suigai",
  "/journal/kachikan-shindan.html": "https://insight.pohoda.jp/guide/kachikan-shindan",
  "/journal/kyu-taishin-miwakekata.html": "https://yane.pohoda.jp/guide/kyu-taishin-miwakekata",
  "/journal/morido-ekijoka-shirabekata.html": "https://yane.pohoda.jp/guide/morido-ekijoka-shirabekata",
  "/journal/seikaku-shindan-fukusuu-shiten.html": "https://insight.pohoda.jp/guide/seikaku-shindan-muryo",
  "/journal/seikaku-shindan-muryo.html": "https://insight.pohoda.jp/guide/seikaku-shindan-muryo",
  "/journal/self-disclosure-ai-era.html": "https://insight.pohoda.jp/guide/self-disclosure-ai-era",
  "/journal/shinsui-soutei-chintai.html": "https://yane.pohoda.jp/guide/shinsui-soutei-chintai",
  "/journal/shukatsu-jibun-bunseki-tool.html": "https://insight.pohoda.jp/guide/shukatsu-jibun-bunseki-tool",
  "/journal/strengths-finder-muryo.html": "https://insight.pohoda.jp/guide/strengths-finder-muryo",
  "/journal/youto-chiiki-kenpeiritsu.html": "https://yane.pohoda.jp/guide/youto-chiiki-kenpeiritsu",
  "/katachi-story.html": "https://pohoda.jp/katachi.html#screens-detail",
  "/keep-in-touch-story.html": "https://pohoda.jp/keep-in-touch.html#screens-detail"
};

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/v/")) return videoLink(url, request, env);
    if (MOVED[url.pathname]) return Response.redirect(MOVED[url.pathname], 301);
    if (url.pathname.startsWith("/media-entry/")) return entry(url,request,env);
    if (url.pathname.startsWith("/go/")) return go(url, request, env);
    if (url.pathname.startsWith("/yorichika/api/")) return yorichika(url, request, env, ctx);
    const res = await route(url, request, env);
    if (res.status !== 404) return res;
    let page = await env.ASSETS.fetch(new URL("/404.html", url));
    if (page.status === 404) page = await fetch(url.origin + "/404.html");
    if (!page.ok) return res;
    return new Response(page.body, { status: 404, headers: page.headers });
  },
};

async function route(url, request, env) {
  const path = url.pathname;
  const get = (p) => env.ASSETS.fetch(new URL(p + url.search, url), request);
  if (path.endsWith("/")) return get(path + "index.html");
  const res = await get(path);
  if (res.status !== 404 || /\.[^/]*$/.test(path)) return res;
  const html = await get(path + ".html");
  if (html.status !== 404) return html;
  if ((await get(path + "/index.html")).status !== 404) {
    return Response.redirect(url.origin + path + "/" + url.search, 301);
  }
  return res;
}

// 記事から App Store へ。/go/<App Store の数字のID>?at=top|mid|card|qr&from=<記事> → 1回数えてから App Store へ 302。
// ct は入口の種類ごと（記事ごとに分けると ASC が5未満を隠して見えなくなる）。記事ごとの数はここの記録で見る。
// 記録するのはアプリ・入口・記事・端末の種類だけ（IP などは残さない）。2026-12-10
const GO_AT = new Set(["top", "mid", "card", "qr", "page"]);
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|curl|wget|python|headless/i;
const MEDIA = [
  ["qiita", "4e24072c57b5264d5399", "pilates-karte-template", "6815231799"],
  ["zenn", "5cbeac56fa3009", "mogi-mensetsu-check-sheet", "6818479447"]
];
function entry(url,request,env) {
  const row = MEDIA.find(r => url.pathname === "/media-entry/"+r[1]);
  if (!row || request.method !== "POST" || request.headers.get("origin") !== url.origin)
    return new Response(null,{status:404});
  if (!BOT.test(request.headers.get("user-agent") || "")) {
    try { env.MEDIA.writeDataPoint({indexes:[row[0]],blobs:[row[0],row[2]],doubles:[1]}); }
    catch { return new Response(null,{status:503}); }
  }
  return new Response(null,{status:204});
}
function go(url, request, env) {
  const m = url.pathname.match(/^\/go\/(\d{6,12})\/?$/);
  if (!m) return new Response("Not found", { status: 404 });
  const at = GO_AT.has(url.searchParams.get("at")) ? url.searchParams.get("at") : "other";
  const ua = request.headers.get("user-agent") || "";
  const media = MEDIA.find(r => r[0] === url.searchParams.get("media") &&
    r[2] === url.searchParams.get("from") && r[3] === m[1])?.[0] || "";
  if (!BOT.test(ua)) {
    let from = (url.searchParams.get("from") || "").replace(/[^a-z0-9-]/gi, "").slice(0, 80);
    if (!from) {
      try { from = new URL(request.headers.get("referer") || "").pathname.slice(0, 80); } catch { from = ""; }
    }
    const device = /iPhone|iPad|iPod/.test(ua) ? "ios" : /Android|Mobile/.test(ua) ? "mobile" : "desktop";
    try { env.GO?.writeDataPoint({ indexes: [m[1]], blobs: [m[1], at, from, device, media], doubles: [1] }); } catch { /* 数え損ねても転送は止めない */ }
  }
  const dest = `https://apps.apple.com/jp/app/id${m[1]}?pt=128987033&ct=${media ? media+"-pohoda" : "seo-"+at}&mt=8`;
  return new Response(null, { status: 302, headers: { Location: dest, "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
}

// ヨリチカの先行登録。2026-12-17
//   POST /yorichika/api/join   {email, ref, pair, hp}  → {code, t?}（t は新しい登録のときだけ）
//   POST /yorichika/api/iphone {t, iphone}             → 任意の質問「ふたりとも iPhone？」
//   POST /yorichika/api/idea   {text, hp, t?, source?, v?} → ご意見・機能の要望（D1 に保存し、info@ にもメールで届ける）
//   POST /yorichika/api/view   {ref}                   → ページを見た数（日・入口・端末ごとの合計だけ。IP は残さない）
//   GET  /yorichika/api/unsub?t=…                      → お知らせの停止
// 数を見る: npx wrangler d1 execute yorichika-waitlist --remote --command "SELECT ref, COUNT(*) FROM signups GROUP BY ref"
const Y_REF = /^[a-z0-9_-]{1,24}$/;
const Y_MAIL = /^[^\s@<>"',;]{1,64}@[^\s@<>"',;]+\.[a-z]{2,}$/i;
const yJson = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store", "x-robots-tag": "noindex" } });
const yRand = (n) => { const a = "abcdefghjkmnpqrstuvwxyz23456789", b = crypto.getRandomValues(new Uint8Array(n)); return [...b].map((x) => a[x % a.length]).join(""); };
const yDevice = (ua) => (/iPhone|iPad|iPod/.test(ua) ? "ios" : /Android|Mobile/.test(ua) ? "mobile" : "desktop");

async function yorichika(url, request, env, ctx) {
  const db = env.YORICHIKA;
  const op = url.pathname.slice("/yorichika/api/".length);
  const ua = request.headers.get("user-agent") || "";
  if (op === "unsub") {
    // メールの安全確認が GET でリンクを先に開いても止まらないように、止めるのは POST だけ（ボタン・ワンクリック配信停止）。
    const t = url.searchParams.get("t") || "";
    const page = (msg) => new Response(`<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><meta name=robots content=noindex><title>ヨリチカ</title><div style="font-family:-apple-system,sans-serif;padding:40px 24px;line-height:1.8;max-width:520px">${msg}</div>`, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
    if (request.method === "POST") {
      if (t) await db.prepare("UPDATE signups SET unsub_at = ? WHERE token = ? AND unsub_at IS NULL").bind(new Date().toISOString(), t).run();
      return page("お知らせのメールを止めました。<br>登録の情報を消したいときは info@pohoda.jp までご連絡ください。");
    }
    return page(`ヨリチカのお知らせのメールを止めますか？<form method=post action="?t=${encodeURIComponent(t)}" style="margin-top:20px"><button style="font-size:16px;padding:12px 22px;border-radius:24px;border:0;background:#1C1B19;color:#F5F3EF">止める</button></form>`);
  }
  if (request.method !== "POST") return yJson({ error: "method" }, 405);
  let body;
  try { body = await request.json(); } catch { return yJson({ error: "json" }, 400); }
  const ref = Y_REF.test(body.ref || "") ? body.ref : "direct";
  if (op === "view") {
    if (!BOT.test(ua)) {
      await db.prepare("INSERT INTO views (day, ref, device, n) VALUES (?, ?, ?, 1) ON CONFLICT(day, ref, device) DO UPDATE SET n = n + 1")
        .bind(new Date().toISOString().slice(0, 10), ref, yDevice(ua)).run();
    }
    return yJson({ ok: true });
  }
  if (op === "iphone") {
    const v = ["both", "me", "unknown"].includes(body.iphone) ? body.iphone : null;
    if (v && body.t) await db.prepare("UPDATE signups SET iphone = ? WHERE token = ?").bind(v, String(body.t)).run();
    return yJson({ ok: true });
  }
  if (op === "idea") {
    const text = String(body.text || "").trim().slice(0, 1000);
    if (body.hp || text.length < 2) return yJson({ ok: true }); // 見えない欄に入力がある = 機械。受け取ったふりだけする
    const day = new Date().toISOString().slice(0, 10);
    // ponytail: 1日500件で止める（荒らし対策の上限）。足りなくなったら Turnstile を足す
    const n = await db.prepare("SELECT COUNT(*) AS n FROM ideas WHERE created_at >= ?").bind(day).first();
    if (n && n.n >= 500) return yJson({ error: "busy" }, 429);
    const source = body.source === "app" ? "app" : "web";
    const v = source === "app" ? String(body.v || "").slice(0, 20) : null;
    const t = typeof body.t === "string" && /^[a-z0-9]{20}$/.test(body.t) ? body.t : null;
    const at = new Date().toISOString();
    await db.prepare("INSERT INTO ideas (created_at, source, app_version, token, text) VALUES (?, ?, ?, ?, ?)").bind(at, source, v, t, text).run();
    // 2年より前のものは、そのつど消す
    await db.prepare("DELETE FROM ideas WHERE created_at < ?").bind(new Date(Date.now() - 730 * 86400_000).toISOString()).run();
    ctx.waitUntil(yIdeaMail(env, source, v, text).catch((e) => console.log("yorichika idea mail", e && e.message)));
    return yJson({ ok: true });
  }
  if (op !== "join") return yJson({ error: "not_found" }, 404);
  if (body.hp) return yJson({ code: yRand(8) }); // 見えない欄に入力がある = 機械。登録したふりだけする
  const email = String(body.email || "").trim().toLowerCase();
  if (email.length > 254 || !Y_MAIL.test(email)) return yJson({ error: "email" }, 400);
  const found = await db.prepare("SELECT code FROM signups WHERE email = ?").bind(email).first();
  if (found) return yJson({ again: true }); // 登録済みの番号は返さない（他人のアドレスで相手の番号を取れないように）。リンクは受付メールにある
  const pair = /^[a-z0-9]{8}$/.test(body.pair || "") ? body.pair : null;
  const code = yRand(8), token = yRand(20);
  await db.prepare("INSERT INTO signups (email, code, token, pair_of, ref, device, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)")
    .bind(email, code, token, pair, pair ? "pair" : ref, yDevice(ua), new Date().toISOString()).run();
  ctx.waitUntil(yWelcome(env, email, code, token, !!pair).catch((e) => console.log("yorichika mail", e && e.message)));
  return yJson({ code, t: token });
}

async function yIdeaMail(env, source, v, text) {
  if (!env.EMAIL || !env.YORICHIKA_FROM) return;
  const m = /^(.*?)\s*<([^>]+)>$/.exec(env.YORICHIKA_FROM);
  const where = source === "app" ? `アプリ（${v || "版不明"}）` : "先行登録のページ";
  await env.EMAIL.send({ to: "info@pohoda.jp", from: { name: m[1], email: m[2] }, subject: `ヨリチカへのご意見が届きました（${where}）`,
    text: `ヨリチカにご意見・機能の要望が届きました。\n送った場所: ${where}\n\n${text}\n\n――\n一覧: npx wrangler d1 execute yorichika-waitlist --remote --command "SELECT created_at, source, text FROM ideas ORDER BY id DESC LIMIT 50"` });
}

async function yWelcome(env, to, code, token, fromPair) {
  if (!env.EMAIL || !env.YORICHIKA_FROM) return;
  const m = /^(.*?)\s*<([^>]+)>$/.exec(env.YORICHIKA_FROM);
  const text = [
    "ヨリチカの先行登録を受け付けました。ありがとうございます。",
    "",
    "準備ができたら、このアドレスにお知らせします。",
    "・App Store での予約の開始",
    "・App Store での公開",
    "",
    fromPair ? "おふたりとも登録が済みました。" : "ふたりで使うアプリなので、相手にもこのリンクを送ってください。",
    fromPair ? "" : `https://pohoda.jp/yorichika/?p=${code}`,
    "",
    "お知らせが要らなくなったら、こちらから止められます。",
    `https://pohoda.jp/yorichika/api/unsub?t=${token}`,
    "",
    "――",
    "Pohoda（ポホダ）　https://pohoda.jp/",
    "お問い合わせ: info@pohoda.jp",
    "事業者の情報: https://pohoda.jp/legal/tokushoho",
  ].filter((l, i, a) => !(l === "" && a[i - 1] === "")).join("\n");
  await env.EMAIL.send({ to, from: { name: m[1], email: m[2] }, subject: "ヨリチカの先行登録を受け付けました", text,
    headers: { "List-Unsubscribe": `<https://pohoda.jp/yorichika/api/unsub?t=${token}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" } });
}

// SNSのプロフィールと投稿を別集計。行き先は公開済みのアプリに限定。
const videoApps = new Map(Object.entries({"costs": "6826817393", "graph": "6785250301", "onecrm": "6813791048", "katachiplus": "6815231799", "katachi": "6784926716", "kit": "6776073636", "dayday": "6836320041", "utility": "6815232764", "glidwell": "6785211683", "preinterview": "6818479447", "yane": "6817768169", "limitos": "6846631316", "dayglyph": "6835417382", "oneinventory": "6843331276", "bake": "6849480274", "yorichika": "6849050833"}));
function videoLink(url, request, env) {
  const m = /^\/v\/(yt|ig|threads)(?:\/([a-z0-9]+))?\/?$/.exec(url.pathname);
  if (!m || (m[2] && !videoApps.has(m[2]))) return new Response(null,{status:404});
  if (!["GET","HEAD"].includes(request.method)) return new Response(null,{status:405});
  const [,channel,app] = m;
  const id = videoApps.get(app);
  const source = url.searchParams.get("via")==="post" ? "post" : "profile";
  const dest = id ? "https://apps.apple.com/jp/app/id"+id+"?pt=128987033&ct="+channel+"-"+app+"&mt=8"
                  : "https://pohoda.jp/?via="+channel+"#apps";
  const ua=request.headers.get("user-agent")||"";
  const purpose=(request.headers.get("purpose")||"")+" "+(request.headers.get("sec-purpose")||"");
  if (request.method==="GET" && ua && !BOT.test(ua) && !/prefetch|prerender/i.test(purpose)) {
    try {
      if (id) env.GO.writeDataPoint({indexes:[id],blobs:[id,source,"video-"+source,/iPhone|iPad/i.test(ua)?"ios":"other",channel],doubles:[1]});
      else env.MEDIA.writeDataPoint({indexes:[channel],blobs:[channel,"video-profile"],doubles:[1]});
    } catch { /* 記録が失敗しても転送は続ける */ }
  }
  return new Response(null,{status:302,headers:{Location:dest,"Cache-Control":"no-store","X-Robots-Tag":"noindex"}});
}
