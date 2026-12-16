"""Paleta do Órbita: fundo lavanda, cartões de vidro, tinta índigo e roxo-azulado #5552CC.
Uso: python3 tools/palette_orbita.py  (aplica em src/*.dc.html; pode rodar mais de uma vez)."""
import glob, os, re

BODY_OLD = 'body{margin:0;background:#FFFFFF}'
BG = ('background-color: #DCE7F7; background-image: radial-gradient(900px 620px at 88% -8%, rgba(150,196,240,.6), transparent 62%), '
      'radial-gradient(760px 640px at -8% 55%, rgba(255,255,255,.75), transparent 60%), radial-gradient(700px 520px at 60% 110%, rgba(170,205,245,.55), transparent 60%); '
      'background-attachment: fixed')
BODY_NEW = 'body{margin:0;' + BG.replace(': ', ':').replace('; ', ';') + '}'
PURPLE_BODY = ('body{margin:0;background-color:#E2E1F6;background-image:radial-gradient(900px 620px at 88% -8%,rgba(176,170,255,.55),transparent 62%),'
               'radial-gradient(760px 640px at -8% 55%,rgba(255,255,255,.75),transparent 60%),radial-gradient(700px 520px at 60% 110%,rgba(200,196,255,.5),transparent 60%);'
               'background-attachment:fixed}')
ROOTS = [('background: #FFFFFF; font-size: 16px; line-height: 1.5; min-height: 100vh', BG + '; font-size: 16px; line-height: 1.5; min-height: 100vh'),
         ('background: #FFFFFF; font-size: 17px; line-height: 1.6', BG + '; font-size: 17px; line-height: 1.6')]

CARD_OLD = '.card{background:#F5F5F7;'
CARD_NEW = ('.card{background-color:rgba(255,255,255,.34);background-image:linear-gradient(160deg,rgba(255,255,255,.6),rgba(255,255,255,.14));'
            '-webkit-backdrop-filter:blur(30px) saturate(140%);backdrop-filter:blur(30px) saturate(140%);border:1px solid rgba(255,255,255,.8);'
            'box-shadow:inset 0 1px 0 rgba(255,255,255,.95),0 20px 50px rgba(70,60,160,.16);')

MAP = [
    ('rgba(10,108,255,', 'rgba(85,82,204,'),
    ('rgba(0,0,0,', 'rgba(70,60,160,'),
    ('#0A6CFF', '#5552CC'), ('#3D8BFF', '#8F8CF0'), ('#0050CC', '#4644B8'), ('#E6EEFF', '#ECEBFC'),
    ('#000000', '#1F2042'), ('#1D1D1F', '#1F2042'), ('#2C2C2E', '#2F3068'), ('#3A3A3C', '#4A4C74'),
    ('#6E6E73', '#4A4C74'), ('#A1A1A6', '#7C7EA3'), ('#C7C7CC', '#A9A8D0'), ('#D2D2D7', '#D3D3F2'),
    ('#E3E3E8', '#DCDBF3'), ('#E8E8ED', '#E4E3F7'), ('#F5F5F7', 'rgba(255,255,255,.55)'),
]


def apply(html):
    html = html.replace(BODY_OLD, BODY_NEW).replace(PURPLE_BODY, BODY_NEW).replace(CARD_OLD, CARD_NEW)
    for a, b in ROOTS:
        html = html.replace(a, b)
    for a, b in MAP:
        html = re.sub(re.escape(a), b, html, flags=re.I)
    return html


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for f in glob.glob(os.path.join(root, 'src', '*.dc.html')):
        s = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(apply(s))
        print(os.path.basename(f))
