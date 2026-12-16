"""Gera o site estático do Rumavi (pasta dist/) a partir das telas do canvas (.dc.html).

Uso: python3 build.py <pasta_com_os_dc_html>
"""
import os, re, sys, shutil

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'src')
DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')

ROUTES = {
    'Main.dc.html': '/',
    'Painel.dc.html': '/painel',
    'Trabalho.dc.html': '/trabalho',
    'Financas.dc.html': '/financas',
    'Estudo.dc.html': '/estudo',
    'Saude.dc.html': '/saude',
    'Casa.dc.html': '/casa',
    'Habitos.dc.html': '/habitos',
    'Metodo.dc.html': '/metodo',
    'Historico.dc.html': '/historico',
    'SeteDias.dc.html': '/sete-dias',
}

TEMA_JS = "<script>(function(){var t;try{t=localStorage.getItem('rumavi-tema')}catch(e){}if(t!=='claro'&&t!=='escuro')t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'escuro':'claro';var h=document.documentElement;h.dataset.tema=t;if(t==='escuro'){h.style.background='#111A31';h.style.colorScheme='dark';var m=document.querySelector('meta[name=theme-color]');if(m)m.content='#0B1226'}})()</script>"
RUNTIME = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runtime.js')).read()


def between(s, a, b):
    i = s.index(a) + len(a)
    return s[i:s.index(b, i)]


def build(name, route):
    src = open(os.path.join(SRC, name), encoding='utf-8').read()
    title = between(src, '<title>', '</title>')
    lang = re.search(r'<html lang="([^"]+)"', src).group(1)
    xdc = between(src, '<x-dc>', '</x-dc>')
    helmet = between(xdc, '<helmet>', '</helmet>')
    markup = xdc.split('</helmet>', 1)[1]
    m = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S)
    logic = m.group(1)
    # links entre telas viram rotas limpas
    for f, r in ROUTES.items():
        markup = markup.replace(f'href="{f}"', f'href="{r}"').replace(f'href="{f}#', f'href="{r}#')
    html = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="theme-color" content="#1F2042">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
{TEMA_JS}
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Rumavi">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<script src="/instalar.js" defer></script>
{helmet}
</head>
<body>
<div id="app"></div>
<template id="tpl">{markup}</template>
<script>
{RUNTIME}
{logic}
mountDC(Component);
</script>
</body>
</html>
'''
    out = os.path.join(DIST, 'index.html') if route == '/' else os.path.join(DIST, route.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    return out


if __name__ == '__main__':
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for f in ('icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'manifest.webmanifest', '_headers', 'sw.js', 'instalar.js'):
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', f), DIST)
    os.makedirs(os.path.join(DIST, 'entrar'), exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'entrar.html'), os.path.join(DIST, 'entrar', 'index.html'))
    os.makedirs(os.path.join(DIST, 'conta'), exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'conta.html'), os.path.join(DIST, 'conta', 'index.html'))
    for name, route in ROUTES.items():
        print(route, '->', build(name, route))
