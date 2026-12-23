#!/usr/bin/env python3
"""記事の App Store へのリンクを、サイトの転送 /go/<ID>?at=…&from=… に置き換える。何度実行しても同じ結果になる。

  python3 tools/go_links.py .          （journal/*.html と ai-mail-auto/articles/*/index.html）

- 入口の種類 at は、リンクの data-at（top・mid・card）から取る。無ければ card。
- /go/ にするのは自社アプリ（OWN）だけ。他社アプリの出典リンクは App Store への直接リンクのままにする
  （/go/ になっていたら戻す）。新しいアプリを出したら OWN に足す。
- 記事末のカード（jr-appcard）には、パソコンで読む人向けの QR（/assets/qr/<ID>.svg）を1つ足す。
- 転送と記録は worker.js の go()。ct は入口の種類ごとに worker が付ける。
"""
import re
import subprocess
import sys
from pathlib import Path

A = re.compile(r'<a\b([^>]*?)href="https://apps\.apple\.com/jp/app/[^"]*?id(\d+)[^"]*"([^>]*)>')
GO = re.compile(r'<a\b([^>]*?)href="/go/(\d+)\?[^"]*"([^>]*)>')
OWN = set("""6776073636 6784926716 6785211683 6785250301 6813791048 6815231799 6815232764 6817768169
6818479447 6826817393 6835417382 6836320041 6843331276 6846631316 6849050833 6849480274""".split())
QR_NOTE = "パソコンで読んでいる方は、iPhone のカメラでこのコードを読み取ると App Store が開きます。"


def slug(p: Path) -> str:
    return p.parent.name if p.name == "index.html" else p.stem


def rewrite(html: str, frm: str) -> str:
    def sub(m: re.Match) -> str:
        if m.group(2) not in OWN:
            return m.group(0)
        attrs = (m.group(1) + " " + m.group(3)).strip()
        at = (re.search(r'data-at="(top|mid|card)"', attrs) or [None, "card"])[1]
        attrs = re.sub(r'\s*rel="[^"]*"', "", attrs)
        return f'<a {attrs} href="/go/{m.group(2)}?at={at}&amp;from={frm}" rel="nofollow">'.replace("  ", " ").replace("<a  ", "<a ")
    def direct(m: re.Match) -> str:
        if m.group(2) in OWN:
            return m.group(0)
        attrs = re.sub(r'\s*rel="[^"]*"', "", (m.group(1) + " " + m.group(3)).strip())
        return f'<a {attrs} href="https://apps.apple.com/jp/app/id{m.group(2)}" rel="noopener">'.replace("<a  ", "<a ")
    html = GO.sub(direct, A.sub(sub, html))
    card = re.search(r'<div class="jr-appcard-actions">.*?</div>', html, re.S)
    if card and "jr-qr" not in html:
        ids = re.findall(r'href="/go/(\d+)\?', card.group(0))
        if ids:
            qr = (f'\n    <p class="jr-qr"><img src="/assets/qr/{ids[0]}.svg" alt="App Store を開く QR コード" width="96" height="96" loading="lazy">'
                  f'<span>{QR_NOTE}</span></p>')
            html = html[:card.end()] + qr + html[card.end():]
    return html


def qr_svg(root: Path, app_id: str) -> None:
    out = root / "assets" / "qr" / f"{app_id}.svg"
    if out.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["qrencode", "-t", "SVG", "-m", "2", "-s", "4", "--rle", "-o", str(out),
                    f"https://pohoda.jp/go/{app_id}?at=qr"], check=True)


def main(root: str) -> None:
    base = Path(root)
    files = sorted(base.glob("journal/*.html")) + sorted(base.glob("ai-mail-auto/articles/*/index.html"))
    changed = 0
    for p in files:
        old = p.read_text(encoding="utf-8")
        new = rewrite(old, slug(p))
        for app_id in set(re.findall(r'src="/assets/qr/(\d+)\.svg"', new)):
            qr_svg(base, app_id)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"{changed} files changed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        h = ('<p>a <a data-at="top" href="https://apps.apple.com/jp/app/graph/id6785250301?pt=1&amp;ct=x&amp;mt=8" rel="noopener">Graph</a></p>'
             '<div class="jr-appcard-actions"><a class="btn btn-primary" href="https://apps.apple.com/jp/app/id6785250301" rel="noopener">App Store で入手</a></div>')
        t = rewrite(h, "suimin")
        assert 'href="/go/6785250301?at=top&amp;from=suimin" rel="nofollow"' in t, t
        assert 'class="btn btn-primary" href="/go/6785250301?at=card&amp;from=suimin" rel="nofollow"' in t, t
        assert t.count("jr-qr") == 1 and rewrite(t, "suimin") == t
        other = '<a href="https://apps.apple.com/jp/app/id1660354698" rel="noopener">'
        assert rewrite(other, "x") == other
        assert rewrite('<a href="/go/1660354698?at=card&amp;from=x" rel="nofollow">', "x") == other
        assert slug(Path("ai-mail-auto/articles/foo/index.html")) == "foo"
        print("ok")
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else ".")
