#!/usr/bin/env python3
"""日本語ページの共通部品（ヘッダーのナビ・フッター）と、計測タグ・hreflang・サイトマップを1か所の定義からそろえる。

ページやサービスを足したら、このファイルの APPS / WEB / BIZ / JA_NAV / JA_SUPPORT を直して
    python3 tools/sync_chrome.py          # 書き換え
    python3 tools/sync_chrome.py --check  # 差分があれば一覧して終了コード1（書き換えない）
を実行する。本文（<main> など）には触らない。

- ヘッダーは <nav class="nav"> の中だけをそろえる。右のボタン（.nav-cta）はページごとに違うので触らない。
- 紹介ページ（<header class="lp-top"> のあるページ）のヘッダーは、ページごとの目次なので触らない。フッターだけそろえる。
- 英語と他言語のページは、ヘッダー・フッターともそのまま（計測タグだけ足す）。
- 転送用のページ（meta refresh）は対象外。サイトマップからも外す。
- 日本語の法務ページ（pohoda.jp/legal/）は別リポ pohoda-inc/legal が配信する。`--legal <そのリポのパス>` を付けると
  そちらにも同じ部品を流す（付けなければ既存の /legal/ の項目はそのまま残す）。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://pohoda.jp"
BEACON = ("<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
          "data-cf-beacon='{\"token\": \"0edf017e187e4defbdbfdf457f3a7f1a\"}'></script><!-- End Cloudflare Web Analytics -->")

# ---- 日本語
APPS = [("/katachi.html", "KATACHI"), ("/keep-in-touch.html", "Keep In Touch"), ("/glidwell.html", "Glidwell"),
        ("/graph.html", "Graph"), ("/utility.html", "Utility"), ("/costs.html", "Costs"), ("/limitos.html", "Limitos"), ("/bakesum.html", "Bakesum"), ("/dayglyph.html", "Dayglyph"),
        ("/dayday.html", "DayDay"), ("/pre-interview.html", "Pre Interview")]
WEB = [("/ai-mail-auto/", "AI Mail Auto"), ("/yane.html", "YANE"), ("/insight.html", "Insight"), ("/drivescape.html", "DriveScape")]
# 法人向けは、トップの #business・business.html・ここの3か所で同じ顔ぶれにする。
BIZ = [("/business.html", "サービスの一覧と料金"), ("/one-crm.html", "One CRM"), ("/katachi-plus.html", "KATACHI +"),
       ("/one-inventory.html", "One Inventory"), ("/neage/", "ネアゲル"), ("/ai-mail-auto/business/", "AI Mail Auto（会社で使う）"), ("https://yane.pohoda.jp/business/", "YANE for Business"),
       ("/pre-interview-business.html", "Pre Interview（法人・団体）"), ("/development.html", "制作のご依頼")]
JA_NAV = [("/#apps", "アプリ"), ("/business.html", "法人向けサービス"), ("/journal/", "読みもの"), ("/news.html", "お知らせ"),
          ("/#about", "Pohodaについて")]
JA_SUPPORT = [("/legal/support.html", "サポート"), ("/request.html", "要望箱"), ("/news.html", "お知らせ"), ("/journal/", "読みもの"),
              ("/operator.html", "運営者情報"), ("/legal/privacy.html", "プライバシーポリシー"),
              ("/legal/terms.html", "利用規約"), ("/legal/tokushoho.html", "特定商取引法に基づく表記")]

# 日本語ページ ⇔ 英語ページ（hreflang で互いに指す）
EN_PAIRS = {"/": "/en/", "/graph.html": "/en/graph.html", "/katachi.html": "/en/katachi.html",
            "/keep-in-touch.html": "/en/keep-in-touch.html", "/utility.html": "/en/utility.html", "/costs.html": "/en/costs.html",
            "/bakesum.html": "/en/bakesum.html"}
INTL_LEGAL = ("ko", "zh-hant", "es", "pt-br", "fr")


LEGAL_ROOT: Path | None = None


def url_path(f: Path) -> str:
    if LEGAL_ROOT and LEGAL_ROOT in f.parents:
        p = "/legal/" + f.relative_to(LEGAL_ROOT).as_posix()
    else:
        p = "/" + f.relative_to(ROOT).as_posix()
    return p[: -len("index.html")] if p.endswith("index.html") else p


def links(items, indent):
    return "\n".join(f'{indent}<a {"class=" + chr(34) + "nav-sub" + chr(34) + " " if h == "/journal/" and len(indent) == 6 else ""}href="{h}">{t}</a>' for h, t in items)


def col(title, items):
    return f'      <div class="footer-col">\n        <h4>{title}</h4>\n' + links(items, "        ") + "\n      </div>"


def ja_footer(en_extra=()):
    return ('<footer class="site-footer">\n  <div class="wrap">\n    <div class="footer-cols">\n'
            + "\n".join([col("アプリ", APPS), col("Web サービス", WEB), col("法人向けサービス", BIZ), col("サポート・規約", JA_SUPPORT),
                         '      <div class="footer-col">\n        <h4>お問い合わせ</h4>\n'
                         '        <a href="mailto:pohoda.inc@gmail.com">アプリ：pohoda.inc@gmail.com</a>\n'
                         '        <a href="mailto:info@pohoda.jp">法人・お仕事：info@pohoda.jp</a>\n'
                         '        <a href="/about.html" lang="en">About Pohoda (English)</a>\n'
                         '        <a href="/en/" lang="en">Apps in English</a>\n' + "".join(f"        {x}\n" for x in en_extra) + '      </div>'])
            + '\n    </div>\n    <div class="copyright">© 2026 Pohoda（杉本 啓輔）</div>\n  </div>\n</footer>')


def kind(f: Path, text: str) -> str | None:
    if 'http-equiv="refresh"' in text:
        return None                      # 転送用
    if LEGAL_ROOT and LEGAL_ROOT in f.parents:
        return "ja"
    rel = f.relative_to(ROOT).as_posix()
    if rel.split("/")[0] in INTL_LEGAL:
        return "intl"
    if rel.startswith("en/") or rel == "about.html":
        return "en"
    return "ja"


def hreflang(path: str) -> str | None:
    ja = next((j for j, e in EN_PAIRS.items() if path in (j, e)), None)
    if ja is None:
        return None
    en = EN_PAIRS[ja]
    return (f'<link rel="alternate" hreflang="ja" href="{SITE}{ja}">\n'
            f'<link rel="alternate" hreflang="en" href="{SITE}{en}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}{ja}">')


def sync(f: Path, text: str) -> str:
    k = kind(f, text)
    if k is None:
        return text
    path = url_path(f)
    if k == "ja":
        nav = [(h[1:] if path == "/" and h.startswith("/#") else h, t) for h, t in JA_NAV]
        text = re.sub(r'<nav class="nav">.*?</nav>', lambda m: f'<nav class="nav">\n{links(nav, "      ")}\n    </nav>', text, count=1, flags=re.S)
        foot = re.search(r'<footer class="site-footer">.*?</footer>', text, re.S)
        if foot:
            extra = [x for x in re.findall(r'<a [^>]*lang="en"[^>]*>.*?</a>', foot.group(0)) if 'href="/about.html"' not in x and 'href="/en/"' not in x]
            text = text.replace(foot.group(0), ja_footer(extra), 1)
    if k in ("ja", "en"):
        hl = hreflang(path)   # 日本語⇔英語の組があるページだけ（法務ページの多言語の hreflang には触らない）
        if hl:
            text = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?', "", text)
            text = re.sub(r'(<link rel="canonical"[^>]*>\n)', lambda m: m.group(1) + hl + "\n", text, count=1)
    text = text.replace('<meta name="theme-color" content="#15130f">', '<meta name="theme-color" content="#ffffff">')
    if "cloudflareinsights" not in text:
        text = text.replace("</body>", BEACON + "\n</body>", 1)
    return text


def pages():
    main = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "tools" not in p.parts]
    legal = [p for p in LEGAL_ROOT.glob("*.html")] if LEGAL_ROOT else []
    return sorted(main) + sorted(legal)


def sitemap(live: list[Path]) -> str:
    """既存の項目（lastmod・priority・画像）は残し、無いページを足し、消えた・転送のページを外す。"""
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    want = {SITE + url_path(p) for p in live}
    blocks = re.findall(r"  <url>.*?</url>\n", sm, re.S)
    def keep(b):
        loc = re.search(r"<loc>(.*?)</loc>", b).group(1)
        return loc in want or (LEGAL_ROOT is None and loc.startswith(SITE + "/legal/"))
    kept = [b for b in blocks if keep(b)]
    have = {re.search(r"<loc>(.*?)</loc>", b).group(1) for b in kept}
    for p in live:
        loc = SITE + url_path(p)
        if loc in have:
            continue
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(p)], cwd=p.parent,
                           capture_output=True, text=True).stdout.strip() or subprocess.run(
            ["date", "+%Y-%m-%d"], capture_output=True, text=True).stdout.strip()
        kept.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n")
    head = sm[: sm.index("  <url>")]
    return head + "".join(kept) + "</urlset>\n"


def main() -> int:
    global LEGAL_ROOT
    check = "--check" in sys.argv
    if "--legal" in sys.argv:
        LEGAL_ROOT = Path(sys.argv[sys.argv.index("--legal") + 1]).expanduser().resolve()
    changed, live = [], []
    for f in pages():
        text = f.read_text(encoding="utf-8")
        if kind(f, text) is not None and f.name != "404.html":
            live.append(f)
        new = sync(f, text)
        if new != text:
            changed.append(url_path(f))
            if not check:
                f.write_text(new, encoding="utf-8")
    sm_new = sitemap(live)
    if sm_new != (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        changed.append("sitemap.xml")
        if not check:
            (ROOT / "sitemap.xml").write_text(sm_new, encoding="utf-8")
    print(("ずれ" if check else "更新") + f" {len(changed)}件" + ("".join(f"\n  {c}" for c in changed)))
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
