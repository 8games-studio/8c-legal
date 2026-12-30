#!/usr/bin/env python3
"""KING BLAST の「友だちに自慢する」のリンクのページを作る。
使い方: python3 tools/king_blast_get.py [リンクの絵90枚のフォルダ]
行き先と言葉の決まりは 02 の要件書 L-62・L-73。住所は get/<言語>/s050/ と、面の無い get/<言語>/ 。"""
import html, json, pathlib, shutil, sys

SITE = 'https://legal.8consulting.co.jp/king-blast/get/'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'king-blast' / 'get'
IOS_ID = ''        # App Store の番号。空の間は App Store へ移らず、ボタンも出さない
IOS_PROVIDER = ''  # App Store Connect の会社の番号。空なら印を付けない
ANDROID_ID = 'jp.co.eightconsulting.kingblast'
LP = 'https://8consulting.co.jp/lp/8games_02/'  # 日本語だけ

STAGES = {50: '072', 70: '094', 120: '099', 170: '072', 220: 'w02', 270: '145',
          320: '117', 370: '125', 420: '132', 470: 'w04'}
PLAIN = '019'
# 題、無料、広告なし、課金の注記、ボタンの上の文
WORDS = {
    'ja': ('三国志縁戯 KING BLAST', '無料プレイ', '広告なし', '※アイテム課金あり', '下のボタンをタップすると、<br>無料でダウンロードできます'),
    'en': ('KING BLAST: Three Kingdoms', 'Free to play', 'No ads', 'In-app purchases', 'Download it free<br>with the button below'),
    'ko': ('삼국지 퍼즐 KING BLAST', '무료 플레이', '광고 없음', '앱 내 구매 있음', '아래 버튼을 누르면<br>무료로 다운로드할 수 있어요'),
    'zh-Hant': ('三國志益智遊戲「KING BLAST」', '免費遊玩', '無廣告', '提供應用程式內購買', '點一下下方按鈕，<br>即可免費下載'),
    'zh-Hans': ('三国志益智游戏「KING BLAST」', '免费游玩', '无广告', '含App内购买', '点一下下方按钮，<br>即可免费下载'),
    'th': ('KING BLAST: Three Kingdoms', 'เล่นฟรี', 'ไม่มีโฆษณา', 'มีการซื้อในแอป', 'แตะปุ่มด้านล่าง<br>เพื่อดาวน์โหลดฟรี'),
    'vi': ('KING BLAST: Three Kingdoms', 'Chơi miễn phí', 'Không quảng cáo', 'Có mua hàng trong ứng dụng', 'Nhấn nút bên dưới<br>để tải miễn phí'),
    'pt': ('KING BLAST: Three Kingdoms', 'Jogue grátis', 'Sem anúncios', 'Compras no app', 'Toque no botão abaixo<br>para baixar grátis'),
    'es': ('KING BLAST: Three Kingdoms', 'Juega gratis', 'Sin anuncios', 'Compras en la app', 'Toca el botón de abajo<br>para descargarlo gratis'),
}
# 広い画面はストアのボタンが2つ並ぶので、1つに限らない言い方にする（日本語のパソコンは LP へ移る）
WIDE = {
    'en': 'Download it free below',
    'ko': '아래에서 무료로 다운로드할 수 있어요',
    'zh-Hant': '可從下方免費下載',
    'zh-Hans': '可从下方免费下载',
    'th': 'ดาวน์โหลดฟรีได้ด้านล่าง',
    'vi': 'Tải miễn phí bên dưới',
    'pt': 'Baixe grátis abaixo',
    'es': 'Descárgalo gratis aquí abajo',
}
MARKS = {
    'ja': ('Apple、Appleのロゴ、App Storeは、Apple Inc.の商標です。', 'Google PlayおよびGoogle Playロゴは、Google LLCの商標です。'),
    '': ('Apple, the Apple logo and App Store are trademarks of Apple Inc.', 'Google Play and the Google Play logo are trademarks of Google LLC.'),
}

PAGE = '''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="robots" content="noindex">
<meta name="description" content="{about}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="KING BLAST">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{about}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{root}a/page.css">
</head>
<body>
<main>
<img class="hero" src="{root}a/hero.jpg" width="1170" height="1314" alt="KING BLAST">
<div class="get">
<p class="tags"><b><img src="{root}a/ic1.png" alt="">{free}</b><b><img src="{root}a/ic2.png" alt="">{noads}</b></p>
<p class="say">{say}</p>{wide}
<p class="stores"><a id="ios"{hide}><img class="apple" src="{root}a/{badge}" alt="App Store"></a><a id="android" href="{android}"><img class="google" src="{root}a/play_{lang}.png" alt="Google Play"></a></p>
<p class="note">{paid}</p>
<p class="mark"><span id="ios-mark"{hide}>{apple}</span> <span id="android-mark">{google}</span></p>
</div>
</main>
<script>const GO={go};</script>
<script src="{root}a/go.js"></script>
</body>
</html>
'''

CSS = '''*{box-sizing:border-box;margin:0}
[hidden]{display:none!important}
body{min-height:100vh;background:#fff;color:#0d2350;font-family:system-ui,"Hiragino Sans","Noto Sans JP",sans-serif;text-align:center}
main{max-width:430px;margin:0 auto}
.hero{display:block;width:100%;height:auto;max-height:max(300px,calc(100vh - 236px));object-fit:cover;object-position:50% 0;border-bottom:4px solid #0d2350}
.get{padding:11px 8px 16px}
.tags{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 11px}
.tags b{display:flex;align-items:center;gap:8px;height:34px;padding-right:18px;border:2px solid #0d2350;border-radius:17px;background:linear-gradient(#ffdc55,#ffc21c);font-size:17px;font-weight:900;white-space:nowrap}
.tags img{width:30px;height:30px}
.say{margin:6px 0 10px;font-size:17px;font-weight:900;line-height:1.45}
.wide{display:none}
.stores{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:14px}
.stores a{display:block}
.stores img{display:block}
.apple{height:56px;width:auto}
.google{height:73px;width:auto;margin:-8px 0}
.note{margin-top:10px;font-size:14px;font-weight:700}
.mark{margin-top:6px;font-size:10px;line-height:1.4;color:#444}
@media (min-width:700px){
body{display:flex;align-items:center;padding:24px 0;background:#8fb4d8 url(back.jpg) center/cover fixed}
main{width:430px;overflow:hidden;border-radius:28px;background:#fff;box-shadow:0 10px 36px rgba(13,35,80,.28)}
.hero{max-height:max(300px,calc(100vh - 270px))}
.say:has(+.wide){display:none}
.wide{display:block}
}
'''

JS = '''// 開いた端末で行き先を替える。移れない時は、その端末のストアのボタンだけを残す。
// iPad の Safari は Mac と名乗るので、触れる画面かどうかも見る。
const ua = navigator.userAgent;
const apple = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const android = /Android/.test(ua);
const drop = id => { for (const i of [id, id + '-mark']) document.getElementById(i).hidden = true; };
if (GO.ios) document.getElementById('ios').href = GO.ios;
if (android) { drop('ios'); location.replace(GO.android); }
else if (apple) { drop('android'); if (GO.ios) location.replace(GO.ios); }
else if (GO.lp) location.replace(GO.lp);
'''

ROOT = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KING BLAST</title>
<meta name="robots" content="noindex">
</head>
<body>
<p><a href="ja/">KING BLAST</a></p>
<script>
const l = navigator.language || 'ja';
const zh = /^zh-(Hant|TW|HK|MO)/i.test(l) ? 'zh-Hant' : 'zh-Hans';
const s = l.slice(0, 2).toLowerCase();
location.replace((s === 'zh' ? zh : ['ja', 'ko', 'th', 'vi', 'pt', 'es'].includes(s) ? s : 'en') + '/');
</script>
</body>
</html>
'''


def page(lang, stage):
    title, free, noads, paid, say = WORDS[lang]
    content = f's{stage:03d}' if stage else 'v000'
    mark = f'utm_source=game&utm_medium=share&utm_campaign=k0&utm_content={content}'
    android = f'https://play.google.com/store/apps/details?id={ANDROID_ID}&referrer=' + mark.replace('=', '%3D').replace('&', '%26')
    ios = f'https://apps.apple.com/app/id{IOS_ID}' if IOS_ID else ''
    if ios and IOS_PROVIDER:
        ios += f'?pt={IOS_PROVIDER}&ct=game_k0_{content}&mt=8'
    apple, google = MARKS.get(lang, MARKS[''])
    path = f'{lang}/' + (f's{stage:03d}/' if stage else '')
    go = {'ios': ios, 'android': android, 'lp': f'{LP}?{mark}' if lang == 'ja' else ''}
    badge = f'ios_{lang}.svg' if (OUT / 'a' / f'ios_{lang}.svg').exists() else 'ios_en.webp'
    e = html.escape
    text = PAGE.format(
        lang=lang, title=e(title), about=e('・'.join([free, noads, paid.lstrip('※')]) if lang == 'ja' else ' / '.join([free, noads, paid])),
        url=SITE + path, image=f'{SITE}og/{lang}_{STAGES.get(stage, PLAIN)}.jpg', root='../../' if stage else '../',
        free=e(free), noads=e(noads), paid=e(paid), say=say, wide=f'<p class="say wide">{WIDE[lang]}</p>' if lang in WIDE else '', badge=badge, android=e(android),
        hide='' if ios else ' hidden', apple=e(apple), google=e(google), go=json.dumps(go))
    f = OUT / path / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding='utf-8')


def main():
    (OUT / 'a').mkdir(parents=True, exist_ok=True)
    (OUT / 'a' / 'page.css').write_text(CSS, encoding='utf-8')
    (OUT / 'a' / 'go.js').write_text(JS, encoding='utf-8')
    (OUT / 'index.html').write_text(ROOT, encoding='utf-8')
    for lang in WORDS:
        for stage in [0, *STAGES]:
            page(lang, stage)
    if len(sys.argv) > 1:
        (OUT / 'og').mkdir(exist_ok=True)
        for lang in WORDS:
            for who in {PLAIN, *STAGES.values()}:
                shutil.copyfile(pathlib.Path(sys.argv[1]) / f'{lang}_{who}.jpg', OUT / 'og' / f'{lang}_{who}.jpg')


main()
