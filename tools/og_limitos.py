#!/usr/bin/env python3
"""Limitos の共有用画像（assets/og/og-limitos.png）を作る。型は aima_assets.py の og() と同じ（HTML を Chrome で撮る）。
アイコンは Limit リポの Assets.xcassets の AppIcon-1024.png（なければ assets の小さい版）。"""
import subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
ICON = Path('/Users/keisuke/Desktop/Projects/Limit/Limit/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png')
if not ICON.exists():
    ICON = ROOT / 'assets' / 'limitos-icon.png'

HTML = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><style>
* {{ margin: 0; box-sizing: border-box; }}
body {{ width: 1200px; height: 630px; overflow: hidden; background: linear-gradient(#fbfaf8, #f0eee9); font-family: -apple-system, "Hiragino Sans", sans-serif; color: #1c1b19; position: relative; }}
.ic {{ position: absolute; left: 96px; top: 150px; width: 300px; height: 300px; border-radius: 67px; box-shadow: 0 30px 60px -24px rgba(28,27,25,.35), 0 0 0 1px rgba(28,27,25,.08); }}
.t {{ position: absolute; left: 470px; top: 150px; width: 660px; }}
.k {{ font-size: 24px; color: #5f5a52; }}
.n {{ font-size: 84px; line-height: 1.1; letter-spacing: -.02em; font-weight: 400; margin-top: 14px; }}
.h {{ font-size: 40px; line-height: 1.5; font-weight: 400; margin-top: 30px; }}
.b {{ position: absolute; left: 470px; bottom: 80px; font-size: 22px; color: #8f897f; }}
</style></head><body>
<img class="ic" src="file://{ICON}" alt="">
<div class="t"><div class="k">クレジットカードの引き落とし</div><div class="n">Limitos</div><div class="h">次の引き落としまで、<br>口座のお金で足りるか。</div></div>
<div class="b">Pohoda　pohoda.jp</div>
</body></html>"""

if __name__ == '__main__':
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(HTML)
    out = ROOT / 'assets' / 'og' / 'og-limitos.png'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--window-size=1200,630', f'--screenshot={out}', f'file://{f.name}'], check=True, capture_output=True)
    print('wrote', out.relative_to(ROOT))
