#!/usr/bin/env python3
"""法人向け SaaS の LP（one-crm.html・katachi-plus.html、one-inventory.html）を作る。

型は assets/saas.css。中身は下の PRODUCTS に書き、ページはここから作り直す（手で直さない）。
フッターは、今あるページのものをそのまま使う（tools/sync_chrome.py がそろえるため）。

  python3 tools/saas_lp.py            # 全部
  python3 tools/saas_lp.py one-crm    # 1本だけ

料金を変えたら PRODUCTS の price と、特商法・llms.txt・business.html も直す。
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIL = 'info@pohoda.jp'  # 法人・お仕事の窓口（アプリの問い合わせは pohoda.inc@gmail.com）


def yen(n):
    return f'¥{n:,}'


ONE_CRM = dict(
    slug='one-crm', hero_video='one-crm', name='One CRM', app_id='6813791048', ct='pj-one-crm', icon='onecrm-icon.png',
    title='顧客管理アプリ One CRM｜個人事業主・小さな会社向け（iPhone・iPad・Mac・料金・比較）',
    description='One CRM は、顧客と会ったことを記録するだけで最後に連絡した日・回数・売上が自動で出る顧客管理アプリ。iPhone・iPad・Mac で使え、チームで共有できます。顧客5件まで無料、Pro は使う人1人につき月額980円（税込）。データは自分の iCloud に保存。',
    og_title='One CRM｜顧客・商談・案件を、ひとつの台帳に。',
    og_description='最後に連絡した日も売上も自動で計算。チームで共有でき、データは自分の iCloud に。',
    ld_description='小さな会社・個人事業主の顧客管理。最後に連絡した日・回数・売上を自動計算。チームで共有でき、データは自分の iCloud に保存。',
    free_offer='無料（顧客5件まで）',
    price=dict(month=980),
    kind='個人事業主・小さな会社の顧客管理アプリ（iPhone・iPad・Mac）',
    h1='顧客・商談・案件を、<br>ひとつの台帳に。',
    lead='One CRM は、iPhone・iPad・Mac で使う顧客管理アプリです。会ったことを記録するだけで、最後に連絡した日・回数・売上が自動で出ます。3つの端末で同じ台帳を使い、チームで共有できます。顧客のデータは Pohoda のサーバーを通らず、自分の iCloud に置かれます。',
    assure='顧客5件まで無料・カードの登録なし・アカウント登録なし',
    hero_mac=('onecrm-mac-01-three-columns.jpg', 1880, 957, 'Mac の One CRM。左に顧客の一覧、右に選んだ顧客の最終来店・今月の売上・来店回数とこれまでの記録'),
    hero_phone=('onecrm-iphone-home.jpg', 405, 880, 'iPhone の One CRM のホーム'),
    solve_title='紙やエクセルの顧客管理で、止まりがちなこと',
    solve=[
        ('「あの人、最後に会ったのいつだっけ」', '最後に連絡した日が、自動で出る', '会った日を記録するだけで、最後に連絡した日・回数・今月の売上・累計が顧客ごとに出ます。しばらく連絡していない人はホームに並びます。'),
        ('「外の会社に顧客の情報を預けたくない」', 'データは自分の iCloud に', 'Pohoda はサーバーを持たないので、顧客のデータを受け取ることも見ることもできません。端末と、ご自身の iCloud にだけ置かれます。'),
        ('「数人の会社には、大きな CRM は高い」', '1人 月額980円、プランは1つ', '料金は使う人の数だけ。初期費用も最低の契約期間もなく、1人から始めて、要らなくなったらいつでも解約できます。'),
    ],
    kinds_title='商売の形に合わせた型から始める',
    kinds_intro='最初に型を選ぶと、項目と呼び名がその形に合わせて入ります。あとから自由に作り替えられます。',
    kinds=[
        ('法人営業', '営業代行・士業・制作会社・BtoB の営業', '取引先に担当者を何人でも紐付け、案件を「案件化→見積提示→受注」のような段階で管理します。', 'anken-kanrihyo-template.html', '案件管理表のテンプレート'),
        ('接客・サロン', '美容室・サロン・教室・施術', '来店ごとの記録と売上、次の予約。よく来る人から選ぶだけで、日付の入った記録が開きます。', 'salon-counseling-sheet-template.html', 'カウンセリングシートのテンプレート'),
        ('物販・ハンドメイド', 'ネットショップ・イベント出店・個人の店', 'お客さまごとの注文と金額、リピートの回数。誰がいつ何を買ったかを一つの台帳で追えます。', 'kokyaku-daicho-template.html', '顧客台帳のテンプレート'),
    ],
    feats_intro='顧客の台帳と、会ったことの記録に絞っています。<span class="pro">Pro</span> の印があるものは Pro で使えます。',
    rows=[
        ('顧客ごとの数字が、記録から自動で', '一覧で最後に会った日・回数・累計の売上が並び、選ぶとこれまでの記録が日付順に出ます。',
         ['最後に連絡した日・回数・今月の売上・累計を自動で計算', '状況・タグ・最終来店で絞り込みと並べ替え', '顧客ごとの分析<span class="pro">Pro</span>'],
         ('onecrm-mac-01-three-columns.jpg', 1880, 957, '顧客の一覧と、選んだ顧客の記録')),
        ('記録は、選んで金額を入れるだけ', 'よく来る人がボタンで並び、日付と時刻は入った状態で開きます。対応する iPhone では、話した言葉から記録の下書きも作れます（端末の中で処理）。',
         ['来店・案件・タスク・ノートをその場で追加', '予約や次の連絡の通知', 'しばらく連絡していない顧客・止まった案件がホームに並ぶ'],
         ('onecrm-mac-02-quicklog.jpg', 1880, 957, '来店を記録する画面。顧客を選び、金額とメモを入れて保存する')),
        ('項目も呼び名も、自社のやり方に', '顧客・来店・案件などの「コレクション」と、その中の項目を自由に足せます。案件の段階の選択肢も作り替えられます。',
         ['金額・日付・選択・タグ・評価・写真などの項目', '事業ごとに台帳を分ける（行き来はいつでも）', 'Excel の CSV をそのまま取り込み'],
         ('onecrm-mac-03-customize.jpg', 1880, 957, 'カスタマイズの画面。事業・コレクション・iCloud 同期・バックアップの設定')),
    ],
    more=['メンバーを招待して同じ台帳を使う<span class="pro">Pro</span>', '参加した人を外す・共有をやめるのはオーナーだけ', 'iPhone・iPad・Mac で同じ内容に同期',
          'Face ID でアプリにロック', 'バックアップの書き出しと復元', 'CSV の書き出し（Excel で開ける）',
          '取引先に担当者を何人でも紐付け', 'ライト・ダークの表示', '広告・追跡なし'],
    pricing_intro='有料のプランは、使う人1人につき月額980円の Pro だけです。チームで使うときは、オーナーも参加する人もそれぞれ Pro に登録します。いつでも解約できます。',
    free_items=['顧客は全ビジネス合計で5件まで', '記録・通知・アプリロック', 'バックアップと CSV の書き出し・取り込み', 'iPhone・iPad・Mac で同期'],
    free_name='無料', pro_name='Pro', pro_btn='無料ではじめて、アプリから Pro に',
    pro_sub='税込・いつでも解約できます',
    pro_items=['顧客・コレクション・項目・自動計算の上限なし', 'チームで同じ台帳を使う（日本の App Store）', '顧客ごとの分析', '無料の機能はすべて含む'],
    price_note='価格は税込です。お支払いは App Store（Apple ID）で、請求書払いはありません。1か月ごとの自動更新で、期間が終わる24時間前までに解約すれば、次の請求はありません。すでに買い切りを購入した方は、追加の支払いなしでずっと使えます。詳しくは<a href="./legal/tokushoho.html">特定商取引法に基づく表記</a>へ。',
    compare_intro='大手のクラウド CRM（Salesforce・HubSpot など）と、表計算（Excel・スプレッドシート）で顧客を管理する場合と比べました。One CRM にないものも書いています。',
    compare_cols=['大手のクラウド CRM', '表計算'],
    compare=[
        ('料金の形', '5件まで無料。Pro は1人 月額980円（プランは1つ・初期費用なし）', '1人ごとの月額で、使える機能の違うプランから選ぶ形が中心。無料の版があるものも', '表計算ソフトの料金だけ'),
        ('始めるまで', 'y|入れてすぐ。アカウント登録なし', '会社のアカウントを作り、初期設定をする', '列と関数を自分で作る'),
        ('スマホで記録', 'y|iPhone・iPad・Mac のアプリ', 'y|アプリあり', 'n|小さい画面では入力しにくい'),
        ('最後に連絡した日・売上の集計', 'y|記録するだけで自動', 'y|設定すれば出せる', 'n|関数を自分で組む'),
        ('チームで共有', 'y|招待した人だけ（日本・Pro）', 'y|できる。権限も細かく分けられる', 'y|ファイルの共有で'),
        ('データの置き場所', '端末と自分の iCloud', '提供会社のサーバー', '自分のパソコンかクラウドのドライブ'),
        ('メール配信・自動化・外部連携', 'n|ない', 'y|ある', 'n|ない'),
        ('ブラウザ・Android・Windows', 'n|使えない', 'y|使える', 'y|使える'),
    ],
    compare_note='大手のクラウド CRM の内容は一般的な傾向です。料金や機能は各社の公式サイトで確かめてください。iPhone の顧客管理アプリ6本との比較は<a href="./journal/kokyaku-kanri-app-erabikata.html">顧客管理アプリの選び方と比較</a>にあります。',
    where_intro='顧客の名前や連絡先は、預ける先が少ないほど漏れにくくなります。One CRM は Pohoda のサーバーを使いません。',
    where=[
        ('端末', '入力したデータは、まずこの iPhone・iPad・Mac に保存されます。Face ID でアプリにロックをかけられます。'),
        ('自分の iCloud', '同期がオンのとき、ご自身の Apple アカウントの iCloud に置かれ、ほかの端末と同じ内容になります。同期はオフにもできます。'),
        ('Pohoda のサーバー', 'ありません。データは送られず、Pohoda が見ることもできません。広告・追跡・アカウント登録もありません。'),
    ],
    where_note='チームで共有したデータは、オーナーの iCloud に置かれ、招待した人だけが読み書きできます。詳しくは<a href="./legal/privacy.html">プライバシーポリシー</a>へ。',
    steps_intro='営業の人との打ち合わせはありません。その日のうちに使い始められます。',
    steps=[
        ('アプリを入れる', 'App Store から入れて、商売の形（法人営業・接客・物販）を選びます。アカウント登録はありません。'),
        ('顧客を入れる', '手で足すか、Excel の顧客リストを CSV で取り込みます。5件までは無料で試せます。'),
        ('チームを招待する', '一緒に使う人がいれば、Pro に登録して「チームで使う」から招待を送ります。参加する人もそれぞれ Pro に登録します。'),
    ],
    guide='one-crm-guide.html',
    faq=[
        ('One CRM はどんなサービスですか？', '小さな会社や個人事業主のための顧客管理です。顧客の名前と会ったことを記録すると、最後に連絡した日・回数・今月の売上・累計が自動で出ます。iPhone・iPad・Mac のアプリで使い、チームで同じ台帳を共有できます。'),
        ('無料で使えますか？', 'はい。顧客は全ビジネス合計で5件まで無料です（以前から使っている方は10件のまま）。記録・通知・バックアップ・CSV の書き出しと取り込み・アプリロックは無料のまま使えます。無料の間はカードの登録もありません。Pro にすると、登録件数や項目などの上限がなくなり、顧客ごとの分析とチームでの共有が使えます。'),
        ('チームで使うと、料金はどうなりますか？', 'オーナーも参加する人も、それぞれ Pro（月額980円）に登録します。3人なら月2,940円、5人なら月4,900円です。人数による割り増しや、初期費用はありません。チームでの共有は日本の App Store で使えます。'),
        ('解約すると、入れたデータはどうなりますか？', '消えません。解約しても、期間の終わりまでは Pro のまま使えます。その後は無料の範囲に戻り、登録が古い順に顧客5件（以前から使っている方は10件）まで開けます。それより後の顧客は一覧に残りますが、Pro に登録し直すまで開けません。チームで共有している台帳は、見るだけになります。バックアップと CSV の書き出しは、無料のまま使えます。'),
        ('以前に買い切りで購入しました。月額の登録は必要ですか？', '必要ありません。買い切りを購入した方は、追加の支払いなしで Pro をずっと使えます。'),
        ('データはどこに保存されますか？', '端末と、ご自身の iCloud です（同期は初期設定でオン・オフにもできます）。Pohoda はサーバーを持たず、データを受け取ることも見ることもできません。アカウント登録も不要で、Face ID でロックをかけられます。'),
        ('エクセルや他の顧客管理から移せますか？', 'はい。CSV で取り込めます。Excel で保存した CSV をそのまま読め（UTF-8・Shift_JIS）、1行目の項目名と同じ名前の項目に自動で割り当てます。金額は「1,000」「¥1,000」「1000円」、日付は「2026/1/5」「2026年1月5日」なども読めます。'),
        ('請求書払いはできますか？', 'できません。お支払いは App Store（Apple ID）だけです。領収書は Apple から届くメールか、App Store の購入履歴から出せます。'),
        ('ブラウザや Android・Windows で使えますか？', '使えません。iPhone・iPad・Mac のアプリです。'),
        ('メール配信や、外部サービスとの連携はありますか？', 'ありません。One CRM は顧客と記録の台帳に絞っています。メールの一斉配信や営業の自動化が必要なら、大手のクラウド CRM が向いています。'),
    ],
    final_title='まずは5件、無料で試せます',
    final_foot='運営は Pohoda（杉本 啓輔・個人事業）。日本の事業者向けです。',
    reads=[
        ('kokyaku-kanri-app-erabikata.html', '顧客管理アプリの選び方と比較（2026）', '選び方'),
        ('anken-kanrihyo-template.html', '案件管理表のテンプレート（印刷用・無料）', 'テンプレート'),
        ('kokyaku-kanrihyo-excel.html', '顧客管理表のエクセルの作り方（印刷用シートつき）', 'テンプレート'),
        ('kokyaku-daicho-template.html', '顧客台帳のテンプレート（印刷用・無料）', 'テンプレート'),
        ('salon-counseling-sheet-template.html', '美容室のカウンセリングシート・顧客カルテのテンプレート', 'テンプレート'),
        ('taiou-rireki-kanrihyo.html', '対応履歴の書き方と管理表のテンプレート（印刷用・無料）', 'テンプレート'),
    ],
    pairs=[
        ('./one-inventory.html', 'One Inventory　物を売る店なら、在庫も同じ iPhone・Mac で', '在庫管理'),
        ('./neage/', 'ネアゲル　取引先に値上げをお願いする文書を無料で作れる', '値上げの文書'),
    ],
)

KATACHI_PLUS = dict(
    slug='katachi-plus', hero_video='katachi-plus', name='KATACHI +', app_id='6815231799', ct='pj-katachi-plus', icon='katachi-plus-icon.png',
    title='パーソナルジムのカルテアプリ KATACHI +｜顧客管理・予約台帳（iPhone・iPad・Mac・料金・比較）',
    description='KATACHI + は、パーソナルトレーナーと小さなジム・スタジオのカルテアプリ（電子カルテ）。顧客カルテ・セッション記録・予約台帳・分析を iPhone・iPad・Mac で。スタッフを招待して店舗で共有でき、記録はオーナーの iCloud に保存。1人・顧客5人まで無料、使う人1人につき月額980円（税込）。',
    og_title='KATACHI +｜顧客カルテと予約台帳を、店舗のみんなで。',
    og_description='記録は Pohoda のサーバーを通らず、オーナーの iCloud に。スタッフを招待して店舗で共有。',
    ld_description='パーソナルトレーナーと小さなジム・スタジオの顧客カルテ・セッション記録・予約台帳・分析。スタッフと店舗で共有でき、記録はオーナーの iCloud に保存。',
    free_offer='無料（1人・顧客5人まで）',
    price=dict(month=980),
    kind='パーソナルジム・スタジオのカルテアプリ（iPhone・iPad・Mac）',
    h1='顧客カルテと予約台帳を、<br>店舗のみんなで。',
    lead='KATACHI + は、パーソナルトレーナーと小さなジム・スタジオのための、iPhone・iPad・Mac で使うカルテアプリです。顧客カルテ・セッション記録・予約台帳・分析をひとつにまとめ、スタッフを招待して店舗で共有できます。顧客の記録は Pohoda のサーバーを通らず、オーナーの iCloud に置かれます。',
    assure='1人・顧客5人まで無料・カードの登録なし・アカウント登録なし',
    hero_mac=('katachi-plus-mac-karte.jpg', 1280, 800, 'Mac の KATACHI +。左に今日の予約と顧客の一覧、中央に指導方針と引き継ぎメモ、右にセッションの記録'),
    hero_phone=('katachi-plus-iphone.jpg', 405, 880, 'iPhone の KATACHI + の顧客一覧'),
    solve_title='紙のカルテと別々の道具で、止まりがちなこと',
    solve=[
        ('「担当が替わると、前回の内容が分からない」', 'カルテと申し送りを店舗で共有', '指導方針と引き継ぎメモがカルテのいちばん上に。前回の記録を見ながら、セットを数タップで足せます。'),
        ('「同意書とカウンセリングシートの紙が溜まる」', '同意書もカウンセリングも iPad で', '人体図をタップして気になる部位を記録。同意書はその場で署名してもらい、PDF で残ります。'),
        ('「予約システムは高く、記録は別のノート」', '1人 月額980円、1人で顧客5人までは無料', '予約の受付は今の LINE・電話・予約サービスのまま。受けた予約を台帳に入れ、そのままセッションの記録へ進めます。'),
    ],
    kinds_title='業種を選ぶと、記録の入力欄が変わる',
    kinds_intro='店舗を作るときに業種を選ぶと、種目・記録の入力欄・カウンセリングの質問がその業種に合わせて入ります。',
    kinds=[
        ('筋トレ', 'パーソナルジム', '重量×回数でセットを記録。推定最大重量とボリュームのグラフ、体組成の推移も見られます。', 'personal-training-karte-template.html', 'カルテのテンプレート'),
        ('ピラティス', 'ピラティススタジオ', 'マシン・スプリング・回数・左右を記録。姿勢の変化を写真で見比べられます。', 'pilates-studio-kokyaku-kanri-erabikata.html', 'ピラティススタジオの選び方と比較'),
        ('ヨガ', 'ヨガスタジオ・プライベートレッスン', 'ポーズごとの呼吸数・左右・バリエーションを記録します。', 'personal-gym-counseling-sheet.html', 'カウンセリングシートのテンプレート'),
        ('ストレッチ', 'ストレッチ専門店・整体', '保持時間・方法・強さを記録し、柔軟性を前後で比べられます。', 'trainer-kokyaku-kanri-app-erabikata.html', 'トレーナーの顧客管理の選び方'),
    ],
    feats_intro='カルテ・記録・予約台帳・分析をひとつに。<span class="pro">有料</span> の印があるものは、使う人それぞれが月額980円に登録すると使えます。',
    rows=[
        ('カルテに、方針と申し送り', '顧客を選ぶと、指導方針・引き継ぎメモ・これまでのセッションが1画面に並びます。書いた人と日時が残り、店舗のスタッフ全員が見られます。',
         ['顧客台帳（顔写真・連絡先・生年月日・目的・担当・配慮事項）', 'カウンセリングシート（人体図をタップして部位を記録）', 'iPad でその場で署名する同意書（PDF で保存）'],
         ('katachi-plus-mac-karte.jpg', 1280, 800, '顧客のカルテ。指導方針と引き継ぎメモ、基本情報、セッションの一覧')),
        ('対面のセッションを、速く記録', '前回の重量と回数が出た状態で開き、セットは数タップで足せます。メニューの型から始められ、入力のたびに自動で保存します。',
         ['当日のコンディション（睡眠・疲労・きつさ）', '体重・体脂肪・周径の推移と、同じ向きで並べる姿勢写真', 'その日の記録と推移を PDF のレポートにして顧客に共有'],
         ('katachi-plus-mac-record.jpg', 1280, 800, 'セッションの記録。種目ごとに前回の値と、重量・回数のセット')),
        ('予約台帳から、そのまま記録へ', 'LINE や電話、予約サービスで受けた予約を、日・週で担当者ごとに確認します。予約からそのままセッションの記録へ進めます。',
         ['担当者での絞り込み', '実施済み・キャンセルの記録', '店舗の予約ページのリンクを登録して顧客に送れる'],
         ('katachi-plus-mac-yoyaku.jpg', 1280, 800, '予約台帳の週の表示。担当者ごとの予約と実施済み・キャンセル')),
        ('店舗と担当者の数字を、月ごとに', '顧客数・セッション数・予約数と実施率を、店舗全体と担当者ごとに見られます。',
         ['顧客数と新しく増えた人数の推移', '担当者ごとの顧客数とセッション数', '前月との比較'],
         ('katachi-plus-mac-bunseki.jpg', 1280, 800, '分析の画面。顧客数・セッション数の推移と担当者ごとの数字')),
    ],
    more=['スタッフを招待して店舗で共有<span class="pro">有料</span>', '退職したスタッフを外すと、その人の端末から店舗の記録が消える', '2つ目以降の店舗<span class="pro">有料</span>',
          'お客さまの KATACHI とつなぎ、自主練の記録を受け取る', 'CSV の書き出し', 'CSV の取り込み・バックアップの復元<span class="pro">有料</span>',
          '自動バックアップ（端末内に7世代。2027年1月13日からはオーナーの iCloud にも）', 'Face ID・パスコードでアプリにロック', 'iPhone・iPad・Mac で使える'],
    pricing_intro='1人で使う分は無料です。顧客を6人以上記録する、スタッフを招待して店舗で共有するときは、使う人それぞれが月額980円に登録します。店舗に参加するスタッフも、それぞれ必要です。いつでも解約できます。',
    free_items=['自分の店舗1つで、顧客5人まで', 'セッション・予約・同意書・体組成・写真の記録', '顧客へのレポート・CSV の書き出し・バックアップ', 'お客さまの KATACHI との連携'],
    free_name='1人で使う', pro_name='顧客6人から・スタッフと共有', pro_btn='無料ではじめて、必要になったら登録',
    pro_sub='税込・いつでも解約できます',
    pro_items=['顧客の人数の上限なし', 'スタッフの招待と、店舗への参加', '2つ目以降の店舗', 'CSV の取り込み・バックアップの復元'],
    price_note='価格は税込です。お支払いは App Store（Apple ID）で、請求書払いはありません。1か月ごとの自動更新で、期間が終わる24時間前までに解約すれば、次の請求はありません。すでに買い切りを購入した方は、追加の支払いなしでずっと使えます。詳しくは<a href="./legal/tokushoho.html">特定商取引法に基づく表記</a>・<a href="./legal/katachi-plus-terms.html">利用規約</a>へ。',
    compare_intro='予約・会員管理のシステム（hacomono・STORES 予約など）と、紙や表計算のカルテと比べました。KATACHI + にないものも書いています。',
    compare_cols=['予約・会員管理のシステム', '紙・表計算'],
    compare=[
        ('料金の形', '1人・顧客5人まで無料。使う人1人につき月額980円（初期費用なし）', '店舗ごとの月額が中心。初期費用がかかるものも', '紙代と表計算ソフトの料金だけ'),
        ('顧客が自分で予約', 'n|ない（受けた予約を台帳に記録）', 'y|できる', 'n|ない'),
        ('オンライン決済・回数券', 'n|ない', 'y|ある', 'n|ない'),
        ('トレーニングの記録', 'y|業種ごとの入力欄（重量×回数・マシン・ポーズなど）', '製品による', '書き方を自分で決める'),
        ('カウンセリング・同意書', 'y|iPad で記録・署名して PDF に', '製品による', '紙で保管'),
        ('スタッフで共有', 'y|招待した人だけ（日本・使う人ごとに月額）', 'y|できる', '紙は1冊、表計算はファイルの共有で'),
        ('データの置き場所', '端末とオーナーの iCloud', '提供会社のサーバー', '店舗の棚・パソコン'),
        ('ブラウザ・Android', 'n|使えない', 'y|使える', 'y|使える'),
    ],
    compare_note='予約・会員管理のシステムの内容は一般的な傾向です。料金や機能は各社の公式サイトで確かめてください。予約と決済はそうしたシステム、カルテと記録は KATACHI + と分けて使う店舗もあります。詳しくは<a href="./journal/trainer-kokyaku-kanri-app-erabikata.html">パーソナルトレーナーの顧客管理アプリの選び方と比較</a>・<a href="./journal/pilates-studio-kokyaku-kanri-erabikata.html">ピラティススタジオの顧客管理・予約システムの選び方と比較</a>へ。',
    where_intro='顧客の体や健康の情報は、預ける先が少ないほど安心です。KATACHI + は Pohoda のサーバーを使いません。',
    where=[
        ('端末', '記録は、まずこの iPhone・iPad・Mac に保存されます。Face ID やパスコードでアプリにロックをかけられます。'),
        ('オーナーの iCloud', '店舗のデータは、オーナーの Apple アカウントの iCloud に置かれ、招待したスタッフだけが読み書きできます。'),
        ('Pohoda のサーバー', 'ありません。記録は送られず、Pohoda が受け取ることも見ることもできません。'),
    ],
    where_note='共有には、オーナーとスタッフそれぞれの Apple アカウントと iCloud が必要で、店舗のデータはオーナーの iCloud 容量を使います。医療・診断を目的としたアプリではありません。詳しくは<a href="./legal/katachi-plus-privacy.html">プライバシーポリシー</a>へ。',
    steps_intro='営業の人との打ち合わせはありません。その日のうちに使い始められます。',
    steps=[
        ('店舗を作る', 'App Store から入れて、業種（筋トレ・ピラティス・ヨガ・ストレッチ）と店舗名を決めます。アカウント登録はありません。'),
        ('顧客を入れて記録する', '顧客を足して、カウンセリングとセッションを記録します。顧客5人までは無料で試せます。'),
        ('スタッフを招待する', '店舗の設定の「スタッフを招待」から招待を送ります。月額のプランには、オーナーも参加するスタッフもそれぞれ登録します。'),
    ],
    guide='katachi-plus-guide.html',
    faq=[
        ('KATACHI + はどんなサービスですか？', 'パーソナルトレーナーと小さなジム・スタジオのための、顧客カルテとトレーニング記録のサービスです。顧客台帳、カウンセリングシート、セッションの記録、予約台帳、分析、同意書への署名までをひとつにまとめ、同じ店舗のスタッフ全員で見て記録できます。iPhone・iPad・Mac のアプリで使います。'),
        ('料金はいくらですか？', '1人で使う分は無料で、自分の店舗1つで顧客5人まで記録できます。顧客を6人以上記録する、スタッフを招待して店舗で共有するときは、使う人それぞれが月額980円に登録します。トレーナー3人の店舗なら月2,940円、5人なら月4,900円です。初期費用はありません。'),
        ('解約すると、顧客の記録はどうなりますか？', '消えません。解約しても、期間の終わりまではそのまま使えます。その後も、記録を見ることと書き出すことは続けられます。新しく記録できるのは無料の範囲（共有していない自分の店舗1つ・顧客5人まで）に戻ります。'),
        ('以前に買い切りで購入しました。月額の登録は必要ですか？', '必要ありません。買い切りを購入した方は、追加の支払いなしでずっと使えます。'),
        ('顧客の記録はどこに保存されますか？', '端末と、オーナーの iCloud にだけ保存されます。Pohoda はサーバーを持たず、記録を受け取ることも見ることもできません。Face ID やパスコードでアプリにロックをかけられます。'),
        ('顧客が自分で予約できますか？', 'できません。予約台帳は、LINE や電話、外部の予約サービスで受けた予約を店舗側が記録するものです。顧客への通知もありません。店舗の予約ページのリンクを登録して、顧客に送ることはできます。'),
        ('お客さまの KATACHI とつなぐと、何が届きますか？', 'お客さまが個人用の KATACHI でつけた自主練の記録（筋トレの種目・重量・回数、有酸素の時間・速度・傾斜）が、カルテに届きます。送る項目はお客さまが選びます。体組成・体調・メモ・写真は届きません。店舗で記録したセッションとメニューをお客さまに見せるかは、店舗の設定で選べます。'),
        ('スタッフが辞めたら、記録はどうなりますか？', 'オーナーがその人を店舗から外すと、その人の端末から店舗の記録が消えます。オーナー側の記録は残ります。'),
        ('請求書払いはできますか？', 'できません。お支払いは App Store（Apple ID）だけです。領収書は Apple から届くメールか、App Store の購入履歴から出せます。'),
        ('対応機種と、利用の条件は？', 'iOS 18 以上の iPhone・iPad と、macOS 15 以上の Mac で使えます。ブラウザや Android では使えません。日本国内の事業者向けで、App Store の配信は日本だけです。医療・診断を目的としたアプリではありません。'),
    ],
    final_title='まずは顧客5人まで、無料で試せます',
    final_foot='運営は Pohoda（杉本 啓輔・個人事業）。日本の事業者向けです。',
    reads=[
        ('pilates-studio-kokyaku-kanri-erabikata.html', 'ピラティススタジオの顧客管理・予約システムの選び方と比較（2026）', '選び方'),
        ('trainer-kokyaku-kanri-app-erabikata.html', 'パーソナルトレーナーの顧客管理アプリの選び方と比較（2026）', '選び方'),
        ('personal-training-karte-template.html', 'パーソナルトレーニングのカルテ（テンプレート・印刷用・無料）', 'テンプレート'),
        ('personal-gym-counseling-sheet.html', 'パーソナルトレーニングのカウンセリングシート（パーソナルジム用）', 'テンプレート'),
        ('kaisuken-kanrihyo-template.html', '回数券の管理表（エクセル・印刷用・無料）', 'テンプレート'),
    ],
)

ONE_INVENTORY = dict(
    slug='one-inventory', hero_video='one-inventory', name='One Inventory',
    app_id='6843331276',
    ct='pj-one-inventory', icon='one-inventory-icon.png',
    title='小さなお店の在庫管理アプリ One Inventory｜バーコード・棚卸し・レジ（iPhone・iPad・Mac）',
    description='One Inventory は、入荷と使用を記録するだけで、今の数・足りないもの・期限の近いものが分かる小さなお店の在庫管理アプリ。棚卸しは数えて入れるだけ。iPhone・iPad・Mac で使え、スタッフと共有できます。品目20件まで無料、Pro は記録する人1人につき月額980円（税込）。データは自分の iCloud に保存。',
    og_title='One Inventory｜棚卸しが、数えて終わる。',
    og_description='足りないもの・期限の近いものがひと目で分かる、小さなお店の在庫管理。データは自分の iCloud に。',
    ld_description='小さなお店の在庫管理アプリ。入荷と使用の記録から、今の数・足りないもの・期限の近いものを表示。棚卸し・発注リスト・バーコード・レジに対応し、スタッフと共有できる。データは自分の iCloud に保存。',
    free_offer='無料（品目20件・置き場所1か所まで）',
    price=dict(month=980),
    kind='小さなお店の在庫管理アプリ（iPhone・iPad・Mac）',
    h1='棚卸しが、<br>数えて終わる。',
    lead='入荷と使用を記録するだけで、今の数・足りないもの・期限の近いものが分かります。棚卸しは、棚の順に数えて入れるだけ。カメラでのバーコードの読み取りと、レジの機能もあります。iPhone・iPad・Mac で同じ在庫を使い、スタッフと共有できます。在庫のデータは Pohoda のサーバーを通らず、自分の iCloud に置かれます。',
    assure='品目20件まで無料・カードの登録なし・アカウント登録なし',
    hero_mac=('one-inventory-mac.jpg', 1880, 957, 'Mac の One Inventory のホーム。足りないもの、期限が近いもの、最近の記録が並ぶ'),
    hero_phone=('one-inventory-iphone.jpg', 405, 880, 'iPhone の One Inventory のホーム'),
    solve_title='紙や表計算の在庫管理で、止まりがちなこと',
    solve=[
        ('「棚卸しのたびに、表と数が合わない」', '数えて入れるだけ。合わなかった品目は一覧に', '棚の順に数えて数を入れると、記録と合わなかった品目が一覧に出ます。途中で閉じても、続きから数えられます。'),
        ('「足りないものは、見てまわらないと分からない」', '足りないもの・期限の近いものが、ホームに', '品目ごとに発注点を決めておくと、下回ったものがホームに並びます。期限を入れておけば、近いものから並びます。'),
        ('「店の在庫管理に、月額の高いサービスは重い」', '記録する人1人 月額980円、プランは1つ', '20件・置き場所1か所までは、ずっと無料です。必要になったら、使う人だけ Pro に登録します。初期費用はありません。'),
    ],
    kinds_title='どんな店でも、名前と数から始められる',
    kinds_intro='品目の名前と今の数を入れれば、すぐに使えます。分類・単位・置き場所は、店のやり方に合わせて決められます。',
    kinds=[
        ('カフェ・飲食店', '食材・飲料・紙もの・消耗品', '豆・牛乳・カップのように、届いた分と使った分を記録します。期限を入れておくと、近いものから使えます。', '', ''),
        ('美容室・サロン', '薬剤・カラー剤・店販の商品', '使った分を記録して、足りなくなる前に発注リストを作ります。置き場所を分けて、店頭と倉庫の数を別々に見られます。', '', ''),
        ('雑貨・ハンドメイド', '商品・材料・イベントに持っていく分', '商品や材料の数を記録します。レジをオンにすると、売った分だけ在庫も減ります。', '', ''),
    ],
    feats_intro='在庫の記録、足りないものの発注、棚卸し、売るところまでに絞っています。<span class="pro">Pro</span> の印があるものは Pro で使えます。',
    rows=[
        ('足りないものが、先に分かる', '品目ごとに発注点を決めておくと、その数を下回ったものがホームに並びます。最近の使い方から、あと何日もつかの目安も出ます。',
         ['仕入れ先ごとの発注リストを、メールやメッセージで送る', '入荷のときに期限を入れ、近いものから並べる', '足りないもの・期限のお知らせ<span class="pro">Pro</span>'],
         ('one-inventory-home.jpg', 900, 714, 'ホームの画面。足りないもの（ペーパーフィルター、牛乳、コーヒー豆、卵）と、期限が近いものが並ぶ')),
        ('棚卸しは、数えて終わり', '棚の順に数を入れていきます。終えると、記録と合わなかった品目が一覧に出ます。',
         ['途中で閉じても、続きから数えられる', '置き場所ごとに数える', 'バーコードを読み取って、品目を探す手間なしで記録', 'バーコードのない品目には、QR ラベルを印刷して貼れる'],
         ('one-inventory-count.jpg', 1008, 1040, 'iPhone の棚卸しを終えた画面。数が合わなかった品目が、記録の数と数えた数とともに並ぶ')),
        ('レジで売ると、在庫も減る', 'レジをオンにすると、商品を選ぶか、バーコードを読み取って会計できます。レシートの発行、会計の取り消し、レジ締め、月ごとの売上の書き出しまで、アプリの中で。使わない店では、オフのままで画面に出ません。',
         ['支払い方法を選んで記録する（カードや QR 決済の処理は、しません）', '売った分だけ、在庫が減る', '品目と同じ画面で売る値段を決める'],
         ('one-inventory-sell.jpg', 1380, 620, 'Mac の売る画面。左に商品が並び、右に選んだ商品と合計が出て、会計へ進む')),
        ('在庫の金額や、動いていない在庫も', '仕入れ値を入れた品目から、在庫の金額が出ます。長く使っていない品目や、廃棄・破損の金額も月ごとに見られます。この画面のうち、次の3つは Pro で使えます。',
         ['在庫の金額と、過去の日付の在庫<span class="pro">Pro</span>', '動いていない在庫<span class="pro">Pro</span>', '数が合わない品目と、廃棄・破損の金額<span class="pro">Pro</span>'],
         ('one-inventory-analysis.jpg', 720, 470, '分析の画面。あと何日もつか、在庫の金額、動いていない在庫、数が合わない品目（棚卸しで合わなかった金額）の4つ')),
    ],
    more=['スタッフと同じ在庫を記録<span class="pro">Pro</span>', '参加した人は、Pro がなくても在庫を見られる', '記録した人の名前が残る',
          '置き場所の移動・廃棄の記録', 'エクセルの表から、品目をまとめて追加', 'エーワンの A4 ラベル紙に、QR ラベルを印刷',
          'CSV の書き出し', '電波のない倉庫でも記録できる（つながったときに同期）', '広告・追跡なし'],
    pricing_intro='有料のプランは、記録する人1人につき月額980円の Pro だけです。スタッフと共有するときは、オーナーも記録するスタッフもそれぞれ Pro に登録します。見るだけの人は Pro がなくても使えます。いつでも解約できます。',
    free_items=['品目20件まで（共有していない自分の店すべて合わせて・「使わなくなった」にした品目は数えません）', '置き場所は店ごとに1か所まで', '入荷・使用・棚卸しの記録', 'バーコードの読み取り・レジ', '自分の端末どうしの同期・CSV の書き出し'],
    free_name='無料', pro_name='Pro', pro_btn='無料ではじめて、アプリから Pro に',
    pro_sub='税込・お試し期間なし・いつでも解約できます',
    pro_items=['品目と置き場所がいくつでも', 'スタッフと同じ在庫を記録（日本の App Store）', '足りないもの・期限のお知らせ', '在庫の金額・過去の日付の在庫・動いていない在庫・数が合わない品目', '無料の機能はすべて含む'],
    price_note='価格は税込です。お支払いは Apple アカウントに請求され、1か月ごとに自動更新されます。お試し期間はありません。更新の24時間前までに解約すれば、次の請求はありません。請求書払いはありません。詳しくは<a href="./legal/tokushoho.html">特定商取引法に基づく表記</a>・<a href="./legal/terms.html">利用規約</a>へ。',
    compare_intro='月額の在庫管理サービスと、表計算・紙で在庫を管理する場合と比べました。One Inventory にないものも書いています。',
    compare_cols=['月額の在庫管理サービス', '表計算・紙'],
    compare=[
        ('料金の形', '品目20件まで無料。Pro は記録する人1人 月額980円（プランは1つ・初期費用なし）', '店ごと・機能ごとの月額プランが中心。無料の枠があるものも', '表計算ソフトの料金と、紙代だけ'),
        ('始めるまで', 'y|入れてすぐ。アカウント登録なし', 'アカウントを作り、初期設定をする', '表の形を自分で作る'),
        ('今の数の計算', 'y|入荷と使用を記録するだけで自動', 'y|自動', 'n|数を書き換える（式を組めば計算できる）'),
        ('スマホで記録・バーコード', 'y|iPhone・iPad・Mac のアプリ。バーコードの読み取りあり', 'y|アプリあり。製品による', 'n|紙は数を書き換える。持ち歩くのは1冊だけ'),
        ('棚卸し・足りないもの', 'y|数えて入れると、合わなかった品目が一覧に。発注点で足りないものが並ぶ', 'y|ある', 'n|差を自分で調べる'),
        ('スタッフで共有', 'y|招待した人だけ（日本・記録する人はそれぞれ Pro）', 'y|できる。権限も細かく分けられる', '紙は1冊、表計算はファイルの共有で'),
        ('データの置き場所', '端末と自分の iCloud', '提供会社のサーバー', '自分のパソコンかクラウドのドライブ、紙は店の棚'),
        ('会計ソフト・ほかのレジとの連携', 'n|つながらない', 'y|つながるものが多い', 'n|ない'),
        ('ブラウザ・Android・Windows', 'n|使えない', 'y|使える', 'y|使える'),
    ],
    compare_note='月額の在庫管理サービスの内容は一般的な傾向です。料金や機能は各社の公式サイトで確かめてください。',
    where_intro='仕入れ値や売上は、預ける先が少ないほど漏れにくくなります。One Inventory は Pohoda のサーバーを使いません。',
    where=[
        ('端末', '入力したデータは、まずお使いの iPhone・iPad・Mac に保存されます。バーコードの読み取りも端末の中で行います。'),
        ('自分の iCloud', '同期がオンのとき、ご自身の Apple アカウントの iCloud に置かれ、同じアカウントの端末で同じ内容になります。同期はオフにもできます。記録に変更があった日は、1日1回、iPhone・iPad ではバックアップも iCloud Drive に自動で残します。'),
        ('Pohoda のサーバー', 'ありません。データは送られず、Pohoda が見ることもできません。広告・追跡・アカウント登録もありません。'),
    ],
    where_note='スタッフと共有した店のデータは、オーナーの iCloud に置かれ、招待した人だけが見られます。参加した人には、仕入れ値と売上も見えます。詳しくは<a href="./legal/privacy.html">プライバシーポリシー</a>へ。',
    steps_intro='営業の人との打ち合わせはありません。その日のうちに使い始められます。',
    steps=[
        ('店を作る', 'App Store から入れて、店の名前と最初の置き場所（店頭・倉庫など）を入れます。アカウント登録はありません。'),
        ('品目を入れる', '1つずつ追加するか、エクセルの表を CSV で保存して取り込みます。<a href="./assets/one-inventory-hinmoku.csv">カフェの見本の CSV</a> で、取り込みを試せます。20件までは無料です。'),
        ('スタッフを招待する', '一緒に記録する人がいれば、「設定」の「スタッフと共有」から招待のリンクを送ります。記録する人は、それぞれ Pro に登録します。'),
    ],
    guide='',  # 公開前: one-inventory-guide.html ができたら入れる（空のままなら、導入の流れの下の1行を出さない）
    faq=[
        ('One Inventory はどんなアプリですか？', '小さなお店のための在庫管理アプリです。入荷と使用を記録すると、今の数・足りないもの・期限の近いものが分かります。棚卸し、発注リスト、バーコードの読み取り、レジにも対応しています。iPhone・iPad・Mac で使い、スタッフと同じ在庫を共有できます。'),
        ('飲食店やカフェで使えますか？', '使えます。食材や飲料、紙もの、消耗品を記録できます。入荷のときに期限を入れておくと、近いものから並びます。'),
        ('無料で使えますか？', 'はい。品目20件・置き場所1か所までは、入荷・使用・棚卸しの記録、バーコードの読み取り、レジ、自分の端末どうしの同期、CSV の書き出しを、ずっと無料で使えます。無料の間はカードの登録もありません。Pro にすると、品目と置き場所の上限がなくなり、スタッフとの共有、足りないもの・期限のお知らせ、在庫の金額などの分析が使えます。'),
        ('何人で使うと、いくらですか？', '記録する人それぞれが、Pro（月額980円）に登録します。オーナー1人なら月980円、スタッフ2人と合わせた3人なら月2,940円、5人なら月4,900円です。人数による割り増しや、初期費用はありません。見るだけの人は Pro がなくても使えます。スタッフとの共有は、日本の App Store で使えます。'),
        ('スタッフには何が見えますか？', '共有した店の品目・在庫の数・仕入れ先・仕入れ値・これまでの記録が見えます。レジを使っている店では、売上も見えます。共有していないほかの店は見えません。品目の削除と、店の名前・置き場所・レジの設定の変更は、オーナーだけができます。スタッフが辞めたときは、オーナーが外すと、その人の端末から店が消えます。'),
        ('エクセルの表から移せますか？', 'はい。エクセルの表を CSV で保存して、ホームの「表から追加」で取り込めます。コピーした表を貼り付ける方法もあります。品目名の列があれば、ほかの列はなくてもかまいません。追加される件数を見てから追加でき、間違えたときは取り消せます。一度に読み込めるのは2,000行までです。エクセルのファイル（.xlsx）は、そのままでは読み込めません。「名前を付けて保存」で CSV を選んでください。表から追加できるのはオーナーだけです。<a href="./assets/one-inventory-hinmoku.csv">カフェの見本の CSV</a> も使えます。'),
        ('バーコードは読み取れますか？', 'はい。端末のカメラでバーコードを読み取って、品目を探せます。入荷・使用・棚卸し・レジの会計で使えます。品目にバーコードを入れておくか、表の「バーコード」の列から取り込みます。バーコードのない品目は、QR ラベルを印刷して貼れます。'),
        ('バーコードのない品目は、どう管理しますか？', '品目の QR ラベルを、アプリから印刷して貼れます。量り売りや手作りの品、小分けにしたものなど、バーコードのない品目に使えます。品目の画面の「QRラベル」か、品目タブの「…」から開き、品目と枚数を選んで「印刷」を押します。「PDF を渡す」で、PDF にして渡すこともできます。ラベルには QR・品目名・番号が入り、値段や期限は載りません。バーコードのある品目は、そのバーコードが QR になります。ない品目には、印刷のときに13桁の番号を付けます。使わなくなった品目は選べません。無料でも使えます。'),
        ('QR ラベルは、どの紙に印刷できますか？', 'エーワンの A4 ラベル紙で、24面・44面・65面から選べます。使いかけの紙は、「始める位置」を入れて、空いているところから印刷できます。ずれるときは、横・縦を0.5mmずつ、プラスマイナス5mmまで調整できます。ふつうの紙に印刷して切るときは、「切り取り線を入れる」をオンにしてください。ほかのメーカーの紙は寸法が少し違うことがあるので、調整で合わせてください。A4 の紙を選べるプリンターで印刷します。ラベル専用のプリンターには、対応していません。'),
        ('QR ラベルを読み取るには？', '記録と棚卸しの画面では検索欄のカメラのボタン（カメラで読む）を、レジでは「読み取る」を押して、ラベルを写します。その品目が選ばれます。カメラで読めるのは iPhone・iPad です。Mac では、品目名やバーコードの番号を検索欄に入れて探せます。'),
        ('レジとつながりますか？', 'One Inventory には、レジの機能があります（初期設定はオフです）。売ったものと受け取った金額、支払い方法を記録し、レシートとレジ締めを作ります。カードや QR 決済の処理は、しません。支払いは、お使いの決済サービスで受けてから、支払い方法を選んで記録してください。ほかのレジや会計ソフトとはつながりません。'),
        ('データはどこに保存されますか？', '端末と、ご自身の iCloud です（同期は初期設定でオン・オフにもできます）。Pohoda はサーバーを持たず、データを受け取ることも見ることもできません。アカウント登録も不要です。'),
        ('解約すると、入れたデータはどうなりますか？', '消えません。解約しても、期間の終わりまでは Pro のまま使えます。その後は無料の範囲に戻ります。20件を超えた品目は、見ることと編集はできますが、入荷・使用などの記録と棚卸しはできません。スタッフと共有している店は、見ることと書き出すことだけになります。CSV の書き出しは、無料のまま使えます。'),
        ('足りないもののお知らせは、アプリを閉じていても届きますか？', 'お知らせは Pro の機能で、端末の中で作って表示します。Pohoda のサーバーからは送りません。そのため、アプリを終了していると、次に開くまで出ないことがあります。スタッフ全員への一斉の通知はありません。'),
        ('税の書類や、会計ソフトとの連携はありますか？', 'ありません。記録から在庫の金額は出ますが、確定申告の書類や帳簿は作れません。電子帳簿保存法に沿った保存もしません。レシートの内容と税率は、お店で確かめてください。'),
        ('請求書払いはできますか？', 'できません。お支払いは Apple アカウントへの請求だけです。お試し期間もありません。'),
        ('ブラウザや Android・Windows で使えますか？', '使えません。iOS・iPadOS・macOS 26 以降の iPhone・iPad・Mac のアプリで、日本の App Store で入れられます。'),
    ],
    final_title='まずは20件、無料で試せます',
    final_foot='運営は Pohoda（杉本 啓輔・個人事業）。日本の事業者向けです。',
    reads=[
        ('inshokuten-tanaoroshi-hyo.html', '飲食店の棚卸表テンプレート（エクセル・印刷用・無料）', '棚卸し'),
        ('biyoshitsu-nail-tanaoroshi-hyo.html', '美容室・ネイルサロンの棚卸しと在庫表（エクセル・無料）', '棚卸し'),
        ('handmade-zaiko-kanrihyo.html', 'ハンドメイドの在庫管理表（エクセル・無料）', '在庫管理表'),
        ('tanaoroshi-hyo-kojin-jigyonushi.html', '個人事業主の棚卸表の書き方（記入例つき・エクセル）', '棚卸し'),
    ],
    pairs=[
        ('./one-crm.html', 'One CRM　常連さん・取引先の記録と、次に連絡する日', '顧客管理'),
        ('./neage/', 'ネアゲル　仕入れ値が上がったときの、取引先への値上げのお願い文書', '値上げの文書'),
    ],
)

PRODUCTS = {p['slug']: p for p in (ONE_CRM, KATACHI_PLUS, ONE_INVENTORY)}


def cell(v):
    if v.startswith('y|'):
        return '<span class="yes"></span>' + v[2:]
    if v.startswith('n|'):
        return '<span class="no"></span>' + v[2:]
    return v


def img(src, w, h, alt, extra=''):
    return f'<img src="./assets/screens/{src}" alt="{alt}" width="{w}" height="{h}"{extra}>'


def hero_phone(p):
    """hero_video (assets/video/<名前>-popout.mp4) があれば iPhone の画像の代わりに紹介動画を置く。"""
    v = p.get('hero_video')
    if not v:
        return img(*p['hero_phone'], extra=' class="phone"')
    return (f'<video class="phone" src="./assets/video/{v}-popout.mp4?v=5" poster="./assets/video/{v}-popout.jpg?v=5" width="1080" height="1920" '
            f'autoplay muted loop playsinline preload="metadata" aria-label="{p["name"]} の紹介動画（画面はサンプルデータです）"></video>\n'
            '      <script>document.querySelectorAll(".lp-stage video").forEach(v=>{if(matchMedia("(prefers-reduced-motion: reduce)").matches){v.removeAttribute("autoplay");v.pause()}v.addEventListener("click",()=>v.paused?v.play():v.pause())})</script>')


def render(p):
    url = f'https://pohoda.jp/{p["slug"]}.html'
    app = f'https://apps.apple.com/jp/app/id{p["app_id"]}?pt=128987033&amp;ct={p["ct"]}&amp;mt=8'
    pdf = f'./assets/{p["slug"]}-shiryo.pdf'
    og = f'https://pohoda.jp/assets/og/og-{p["slug"]}.png'
    pr = p['price']
    mail = f'mailto:{MAIL}?subject={p["name"].replace(" ", "%20").replace("+", "%2B")}%20%E3%81%AE%E5%95%8F%E3%81%84%E5%90%88%E3%82%8F%E3%81%9B'

    page = ROOT / f'{p["slug"]}.html'
    old = (page if page.exists() else ROOT / 'one-crm.html').read_text()  # 初回だけ one-crm.html のフッターを借りる
    footer = old[old.index('<footer class="site-footer">'):].replace('<script defer src="/carousel.js"></script>\n', '')

    pro_word = p['pro_name']
    offers = [{"@type": "Offer", "name": p['free_offer'], "price": "0", "priceCurrency": "JPY"},
              {"@type": "Offer", "name": f'{p["name"]} 月額（1人）', "price": str(pr['month']), "priceCurrency": "JPY",
               "priceSpecification": {"@type": "UnitPriceSpecification", "price": str(pr['month']), "priceCurrency": "JPY", "billingDuration": 1, "unitCode": "MON"}}]
    ld = [
        {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": p['name'], "operatingSystem": "iOS, iPadOS, macOS",
         "applicationCategory": "BusinessApplication", "url": url, "downloadUrl": f'https://apps.apple.com/jp/app/id{p["app_id"]}',
         "image": og, "description": p['ld_description'], "inLanguage": "ja", "offers": offers,
         "author": {"@type": "Organization", "name": "Pohoda", "url": "https://pohoda.jp/"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ホーム", "item": "https://pohoda.jp/"},
            {"@type": "ListItem", "position": 2, "name": "法人向けサービス", "item": "https://pohoda.jp/business.html"},
            {"@type": "ListItem", "position": 3, "name": p['name'], "item": url}]},
    ]
    ldhtml = ''.join('<script type="application/ld+json">\n%s\n</script>\n' % json.dumps(x, ensure_ascii=False) for x in ld)

    head = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{p["title"]}</title>
<meta name="description" content="{p["description"]}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#fbfaf8">
<meta name="apple-itunes-app" content="app-id={p["app_id"]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pohoda">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{p["og_title"]}">
<meta property="og:description" content="{p["og_description"]}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{p["og_title"]}">
<meta name="twitter:description" content="{p["og_description"]}">
<meta name="twitter:image" content="{og}">
<link rel="icon" href="/favicon.ico?v=3" sizes="any">
<link rel="icon" href="/favicon-48.png?v=3" type="image/png" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=3">
<link rel="stylesheet" href="./styles.css?v=34">
<link rel="stylesheet" href="./assets/saas.css?v=6">
{ldhtml}</head>'''

    solve = ''.join(f'<div><span class="was">{w}</span><h3>{h}</h3><p>{t}</p></div>' for w, h, t in p['solve'])
    kinds = ''.join(f'<div><h3>{h}</h3><p class="who">{who}</p><p>{t}</p>' + (f'<p><a href="./journal/{href}">{lt}</a></p>' if href else '') + '</div>'
                    for h, who, t, href, lt in p['kinds'])
    rows = ''
    for i, (h, t, items, shot) in enumerate(p['rows']):
        lis = ''.join(f'<li>{x}</li>' for x in items)
        rows += (f'\n    <div class="lp-row{" flip" if i % 2 else ""}">\n      <div><h3>{h}</h3><p>{t}</p><ul>{lis}</ul></div>\n      '
                 f'{img(*shot, extra=chr(32) + "loading=" + chr(34) + "lazy" + chr(34))}\n    </div>')
    more = ''.join(f'<li>{x}</li>' for x in p['more'])
    free_items = ''.join(f'<li>{x}</li>' for x in p['free_items'])
    pro_items = ''.join(f'<li>{x}</li>' for x in p['pro_items'])
    ptable = ''.join(f'<tr><th scope="row">{n}人</th><td>{yen(pr["month"] * n)}</td></tr>' for n in (1, 3, 5))
    ctable = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{cell(c)}</td>' for c in r[1:]) + '</tr>' for r in p['compare'])
    where = ''.join(f'<div{" class=" + chr(34) + "off" + chr(34) if i == 2 else ""}><h3>{h}</h3><p>{t}</p></div>' for i, (h, t) in enumerate(p['where']))
    steps = ''.join(f'<li><h3>{h}</h3><p>{t}</p></li>' for h, t in p['steps'])
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in p['faq'])
    guide_note = f'    <p class="lp-note">画面ごとの手順は<a href="./{p["guide"]}">使い方ガイド</a>にあります。</p>\n' if p['guide'] else ''
    reads = ''.join(f'<li><a href="./journal/{h}"><span>{t}</span><span>{tag}</span></a></li>' for h, t, tag in p['reads'])
    pairs = ''.join(f'<li><a href="{h}"><span>{t}</span><span>{tag}</span></a></li>' for h, t, tag in p.get('pairs', []))
    pairs = f'''
  <section class="lp-sec" aria-labelledby="h-pairs">
    <div class="lp-head"><h2 class="lp-h2" id="h-pairs">一緒に使われる製品</h2></div>
    <ul class="lp-reads">{pairs}</ul>
  </section>
''' if pairs else ''

    body = f'''
<body class="saas">

<header class="lp-top"><div class="lp">
  <a class="m" href="/" aria-label="Pohoda トップ"><img src="./assets/brand/pohoda-mark.svg" alt="" width="30" height="30"></a>
  <a class="up" href="/business.html">法人向けサービス</a>
  <nav aria-label="{p["name"]} のページ内">
    <a class="me" href="#top"><img src="./assets/{p["icon"]}" alt="" width="22" height="22">{p["name"]}</a>
    <a href="#features">機能</a><a href="#pricing">料金</a><a href="#compare">比較</a><a href="#security">安全性</a><a href="#faq">よくある質問</a><a href="{pdf}">資料</a>
  </nav>
  <a class="lp-btn lp-btn-main" href="{app}">無料ではじめる</a>
</div></header>

<main class="lp">
  <section class="lp-hero" id="top">
    <p class="lp-kind">{p["kind"]}</p>
    <h1>{p["h1"]}</h1>
    <p class="lp-lead">{p["lead"]}</p>
    <div class="lp-actions">
      <a class="lp-btn lp-btn-main" href="{app}">無料ではじめる</a>
      <a class="lp-btn lp-btn-sub" href="{pdf}">資料をダウンロード（PDF）</a>
    </div>
    <p class="lp-assure">{p["assure"]}</p>
    <figure class="lp-stage">
      {img(*p["hero_mac"], extra=' class="mac" fetchpriority="high"')}
      {hero_phone(p)}
    </figure>
  </section>

  <section class="lp-sec" aria-labelledby="h-solve">
    <div class="lp-head"><h2 class="lp-h2" id="h-solve">{p["solve_title"]}</h2></div>
    <div class="lp-three">{solve}</div>
  </section>

  <section class="lp-sec" aria-labelledby="h-kinds">
    <div class="lp-head"><h2 class="lp-h2" id="h-kinds">{p["kinds_title"]}</h2><p>{p["kinds_intro"]}</p></div>
    <div class="lp-kinds">{kinds}</div>
  </section>

  <section class="lp-sec" id="features" aria-labelledby="h-feats">
    <div class="lp-head"><h2 class="lp-h2" id="h-feats">機能</h2><p>{p["feats_intro"]}</p></div>{rows}
    <ul class="lp-more">{more}</ul>
  </section>

  <section class="lp-sec" id="pricing" aria-labelledby="h-pricing">
    <div class="lp-head"><h2 class="lp-h2" id="h-pricing">料金</h2><p>{p["pricing_intro"]}</p></div>
    <div class="lp-plans">
      <div class="lp-plan">
        <h3>{p["free_name"]}</h3>
        <div class="amount">¥0</div>
        <p class="sub">カードの登録なし</p>
        <a class="lp-btn lp-btn-sub" href="{app}">無料ではじめる</a>
        <ul>{free_items}</ul>
      </div>
      <div class="lp-plan is-pro">
        <h3>{pro_word}<span class="pro">1人あたり</span></h3>
        <div class="amount">{yen(pr["month"])}<small>/ 月</small></div><p class="sub">{p["pro_sub"]}</p>
        <a class="lp-btn lp-btn-main" href="{app}">{p["pro_btn"]}</a>
        <ul>{pro_items}</ul>
      </div>
    </div>
    <div class="lp-scroll">
      <table class="lp-table lp-price">
        <caption>人数ごとの料金（税込）</caption>
        <thead><tr><th scope="col">使う人</th><th scope="col">月額の合計</th></tr></thead>
        <tbody>{ptable}</tbody>
      </table>
    </div>
    <p class="lp-note">{p["price_note"]}</p>
  </section>

  <section class="lp-sec" id="compare" aria-labelledby="h-compare">
    <div class="lp-head"><h2 class="lp-h2" id="h-compare">ほかの方法との違い</h2><p>{p["compare_intro"]}</p></div>
    <div class="lp-scroll">
      <table class="lp-table lp-compare">
        <thead><tr><th scope="col"></th><th scope="col">{p["name"]}</th><th scope="col">{p["compare_cols"][0]}</th><th scope="col">{p["compare_cols"][1]}</th></tr></thead>
        <tbody>{ctable}</tbody>
      </table>
    </div>
    <p class="lp-note">{p["compare_note"]}</p>
  </section>

  <section class="lp-sec" id="security" aria-labelledby="h-where">
    <div class="lp-head"><h2 class="lp-h2" id="h-where">データの置き場所と安全性</h2><p>{p["where_intro"]}</p></div>
    <div class="lp-where">{where}</div>
    <p class="lp-note">{p["where_note"]}</p>
  </section>

  <section class="lp-sec" aria-labelledby="h-steps">
    <div class="lp-head"><h2 class="lp-h2" id="h-steps">導入の流れ</h2><p>{p["steps_intro"]}</p></div>
    <ol class="lp-steps">{steps}</ol>
{guide_note}  </section>

  <section class="lp-sec" id="faq" aria-labelledby="h-faq">
    <div class="lp-head"><h2 class="lp-h2" id="h-faq">よくある質問</h2></div>
    <div class="lp-faq">{faq}</div>
  </section>

  <section class="lp-final" aria-labelledby="h-final">
    <h2 id="h-final">{p["final_title"]}</h2>
    <p>社内で回す資料は、料金・機能・データの置き場所を1枚の PDF にまとめています。入力なしで開けます。導入前の質問は <a href="{mail}">{MAIL}</a> へ。</p>
    <div class="lp-actions">
      <a class="lp-btn lp-btn-main" href="{app}">無料ではじめる</a>
      <a class="lp-btn lp-btn-sub" href="{pdf}">資料をダウンロード（PDF）</a>
    </div>
    <p class="lp-assure">{p["final_foot"]}</p>
  </section>
{pairs}
  <section class="lp-sec" aria-labelledby="h-reads">
    <div class="lp-head"><h2 class="lp-h2" id="h-reads">読みもの</h2></div>
    <ul class="lp-reads">{reads}</ul>
  </section>
</main>

'''
    return head + body + footer


SHEET_CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 210mm; height: 297mm; padding: 13mm 14mm 11mm; font: 9pt/1.65 -apple-system, "Hiragino Sans", sans-serif;
       color: #5f5a52; background: #fbfaf8; -webkit-print-color-adjust: exact; print-color-adjust: exact; display: flex; flex-direction: column; }
h1, h2, h3, b { font-weight: 500; color: #1c1b19; }
.top { display: flex; justify-content: space-between; align-items: center; font-size: 8.5pt; }
.top span:first-child { display: flex; align-items: center; gap: 6px; color: #1c1b19; font-size: 10pt; }
.top img { width: 18px; height: 18px; border-radius: 5px; }
h1 { font-size: 21pt; line-height: 1.3; letter-spacing: -.02em; margin: 7mm 0 2.5mm; }
.lead { font-size: 9.5pt; max-width: 150mm; }
.shot { display: block; width: 100%; height: 62mm; object-fit: cover; object-position: top left; border: .3mm solid rgba(28,27,25,.16); border-radius: 3mm; margin: 5mm 0; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm 7mm; }
h2 { font-size: 10.5pt; margin: 0 0 1.5mm; }
ul { list-style: none; }
li { position: relative; padding-left: 3.2mm; margin: 0 0 .6mm; }
li::before { content: ""; position: absolute; left: .4mm; top: .62em; width: 1.3mm; height: 1.3mm; border-radius: 50%; background: rgba(28,27,25,.25); }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 1mm 1.5mm; border-bottom: .25mm solid rgba(28,27,25,.1); font-weight: 400; }
thead th { color: #8f897f; font-size: 8pt; }
tbody th, td { color: #1c1b19; }
.note { font-size: 7.5pt; color: #8f897f; margin-top: 1.2mm; }
.foot { margin-top: auto; padding-top: 4mm; border-top: .3mm solid rgba(28,27,25,.16); display: flex; justify-content: space-between; gap: 4mm; font-size: 8pt; white-space: nowrap; }
.foot b { font-size: 9.5pt; }
"""


def render_sheet(p):
    """資料 PDF（A4・1枚）の HTML。フォームなしで誰でも取れる、社内で回す用。"""
    pr = p['price']
    mac = p['hero_mac']
    feats = ''.join(f'<li>{h}</li>' for h, *_ in p['rows']) + ''.join(
        f'<li>{x.split("<span")[0]}</li>' for x in p['more'][:4])
    solve = ''.join(f'<li><b>{h}</b> {t.split("。")[0]}。</li>' for _, h, t in p['solve'])
    prow = ''.join(f'<tr><th>{n}人</th><td>{yen(pr["month"] * n)}</td></tr>' for n in (1, 3, 5))
    where = ''.join(f'<li><b>{h}</b> {t.split("。")[0]}。</li>' for h, t in p['where'])
    steps = ''.join(f'<li><b>{i}. {h}</b> {t.split("。")[0]}。</li>' for i, (h, t) in enumerate(p['steps'], 1))
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><title>{p['name']} 資料</title><style>{SHEET_CSS}</style></head><body>
<div class="top"><span><img src="{ROOT}/assets/{p['icon']}" alt="">{p['name']}</span><span>{p['kind']}</span></div>
<h1>{p['h1'].replace('<br>', '')}</h1>
<p class="lead">{p['lead']}</p>
<img class="shot" src="{ROOT}/assets/screens/{mac[0]}" alt="">
<div class="grid">
  <div><h2>片づくこと</h2><ul>{solve}</ul></div>
  <div><h2>料金（税込・月額）</h2>
    <table><thead><tr><th>使う人</th><th>月額の合計</th></tr></thead><tbody>{prow}</tbody></table>
    <p class="note">{p['assure'].split('・カード')[0]}（カードの登録なし）。いつでも解約できます。お支払いは App Store（Apple ID）。請求書払いはありません。</p></div>
  <div><h2>主な機能</h2><ul>{feats}</ul></div>
  <div><h2>データの置き場所</h2><ul>{where}</ul></div>
  <div><h2>導入の流れ</h2><ul>{steps}</ul></div>
  <div><h2>使える端末</h2><ul><li>iPhone・iPad・Mac（App Store・日本）</li><li>ブラウザ・Android・Windows では使えません</li></ul></div>
</div>
<div class="foot"><span><b>pohoda.jp/{p['slug']}.html</b>　App Store で「{p['name']}」</span><span>問い合わせ {MAIL}　運営 Pohoda（杉本 啓輔）</span></div>
</body></html>"""


CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

if __name__ == '__main__':
    import subprocess
    import tempfile
    for slug in sys.argv[1:] or PRODUCTS:
        p = PRODUCTS[slug]
        (ROOT / f'{slug}.html').write_text(render(p))
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
            f.write(render_sheet(p))
        out = ROOT / 'assets' / f'{slug}-shiryo.pdf'  # assets/docs は .assetsignore の docs で配信されない
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                        f'--print-to-pdf={out}', f'file://{f.name}'], check=True, capture_output=True)
        print('wrote', slug, out.relative_to(ROOT))
