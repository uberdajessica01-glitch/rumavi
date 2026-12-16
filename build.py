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
}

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
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="theme-color" content="#1F2042">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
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
    for f in ('icon.svg', 'icon-192.png', 'icon-512.png', 'manifest.webmanifest', '_headers'):
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', f), DIST)
    os.makedirs(os.path.join(DIST, 'entrar'), exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'entrar.html'), os.path.join(DIST, 'entrar', 'index.html'))
    for name, route in ROUTES.items():
        print(route, '->', build(name, route))
