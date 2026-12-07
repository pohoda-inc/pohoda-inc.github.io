#!/usr/bin/env python3
"""AI Mail Auto の資料 PDF（A4・1枚）と、共有用の画像（1200×630）を作る。

  python3 tools/aima_assets.py

料金や条件を変えたら、下の表と、ai-mail-auto/ の4ページ（index・business・pc・local）の表を両方直す。
"""
import pathlib
import subprocess
import tempfile

from saas_lp import CHROME, MAIL, ROOT, SHEET_CSS

A = f'{ROOT}/assets/ai-mail-auto'


def chrome(html, *args):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(html)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', *args, f'file://{f.name}'], check=True, capture_output=True)


SHEET = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><title>AI Mail Auto 資料</title><style>{SHEET_CSS}
.pics {{ display: grid; grid-template-columns: 1.55fr 1fr; gap: 4mm; margin: 5mm 0; }}
.pics img {{ display: block; width: 100%; height: 56mm; object-fit: cover; object-position: top left; border: .3mm solid rgba(28,27,25,.16); border-radius: 3mm; background: #fff; }}
.forms th, .forms td {{ vertical-align: top; font-size: 8pt; line-height: 1.55; }} .forms tbody th {{ width: 19%; }}
</style></head><body>
<div class="top"><span>AI Mail Auto</span><span>Thunderbird を使う会社の、誤送信防止と AI 返信</span></div>
<h1>誤送信を止めて、返信の時間を減らす。</h1>
<p class="lead">いま使っている Thunderbird に入れるだけ。宛先の食い違いは送る前に止め、返信が必要なメールには AI が下書きを用意します。送るのは必ず本人です。</p>
<div class="pics"><img src="{A}/admin-console.png" alt=""><img src="{A}/card-send-check.png" alt=""></div>
<h2>3つの形（AI が動く場所で選ぶ）</h2>
<table class="forms"><thead><tr><th></th><th>クラウド</th><th>for PC</th><th>社内サーバー</th></tr></thead><tbody>
<tr><th>AI が動く場所</th><td>クラウド（Anthropic の Claude・米国）</td><td>使う人のパソコンの中</td><td>社内に置く Mac の中</td></tr>
<tr><th>メールの中身</th><td>AI を使うときだけ、本文の先頭などを送る</td><td>パソコンの外へ出さない</td><td>会社の外へ出さない</td></tr>
<tr><th>料金</th><td>1人 月980円（税込）・会社は2人から</td><td>1人3万円（税抜・買い切り）</td><td>ライセンス20万円〜＋設定10万円（税抜・買い切り）。Mac の代金は別</td></tr>
<tr><th>用意するもの</th><td>Thunderbird だけ</td><td>メモリ32GB のパソコン</td><td>Mac mini か Mac Studio</td></tr>
<tr><th>訳す・未読のまとめ・添付を読む</th><td>なし</td><td>あり（設定でオン）</td><td>あり（設定でオン）</td></tr>
<tr><th>買う前に試す</th><td>14日間お試し（請求なし）</td><td>14日間お試し（カード不要）・無料の動作チェック</td><td>メールでご相談</td></tr>
</tbody></table>
<div class="grid" style="margin-top:5mm">
  <div><h2>できること</h2><ul><li>宛名と宛先・会社名の食い違いを、送る前に止める</li><li>返信が必要なメールに、AI の下書き</li><li>日本語のメールを本文まで検索</li><li>会社の管理画面（人の追加・停止、会社の決まり）※クラウド</li></ul></div>
  <div><h2>クラウドの情報の扱い</h2><ul><li>送るのは、AI を使うときの本文の先頭・件名・差出人・宛先など</li><li>当方のサーバーは、メールの中身を保存しない</li><li>Anthropic は学習に使わず、原則30日以内に削除</li><li>管理者にも、メールの中身と検索の内容は見えない</li></ul></div>
  <div><h2>導入の流れ（クラウド・会社）</h2><ul><li><b>1. 申し込む</b> 管理者・5分</li><li><b>2. 会社のドメインを登録する</b> 管理者・1分</li><li><b>3. 社員が自分で入れる</b> 1人・3分</li></ul></div>
  <div><h2>支払い</h2><ul><li>クラウド: カード、または請求書払い（銀行振込）</li><li>for PC: カード、または銀行振込</li><li>適格請求書（インボイス）は発行していません</li></ul></div>
</div>
<div class="foot"><span><b>pohoda.jp/ai-mail-auto/business/</b>　Thunderbird 128 以降</span><span>問い合わせ {MAIL}　運営 Pohoda（杉本 啓輔）</span></div>
</body></html>"""


def og(kind, h1, img, fit='left top'):
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><style>
* {{ margin: 0; box-sizing: border-box; }} body {{ width: 1200px; height: 630px; overflow: hidden; background: #fbfaf8; font-family: -apple-system, "Hiragino Sans", sans-serif; color: #1c1b19; position: relative; }}
.t {{ position: absolute; left: 64px; top: 56px; width: 560px; }} .k {{ font-size: 23px; line-height: 1.5; color: #5f5a52; }} h1 {{ font-size: 54px; line-height: 1.32; letter-spacing: -.02em; font-weight: 500; margin: 22px 0 0; }}
.b {{ position: absolute; left: 64px; bottom: 52px; font-size: 26px; font-weight: 500; }} .b small {{ font-size: 20px; font-weight: 400; color: #8f897f; margin-left: 14px; }}
.p {{ position: absolute; left: 640px; top: 70px; width: 760px; height: 500px; border-radius: 18px; border: 1px solid rgba(28,27,25,.16); background: #fff url('file://{img}') no-repeat {fit}; background-size: cover; box-shadow: 0 40px 90px -30px rgba(28,27,25,.4); }}
</style></head><body><div class="t"><div class="k">{kind}</div><h1>{h1}</h1></div><div class="b">AI Mail Auto<small>pohoda.jp</small></div><div class="p"></div></body></html>"""


OGS = {
    'og-ai-mail-auto': ('Thunderbird の AI アドオン', 'メールの返信は、<br>直して送るだけに。', f'{A}/draft.png'),
    'og-ai-mail-auto-business': ('Thunderbird を使う会社の<br>誤送信防止と AI 返信', '誤送信を止めて、<br>返信の時間を<br>減らす。', f'{A}/admin-console.png'),
    'og-ai-mail-auto-pc': ('AI Mail Auto for PC', 'メールは外に出さず、<br>AI はパソコンの<br>中で。', f'{A}/draft.png'),
    'og-ai-mail-auto-local': ('AI Mail Auto 社内サーバー', 'メールを、<br>社外に出さずに<br>AI で。', f'{A}/draft.png'),
}

if __name__ == '__main__':
    chrome(SHEET, '--no-pdf-header-footer', f'--print-to-pdf={ROOT}/assets/ai-mail-auto-shiryo.pdf')
    for name, a in OGS.items():
        chrome(og(*a), '--window-size=1200,630', f'--screenshot={ROOT}/assets/og/{name}.png')
        print('wrote', name)
