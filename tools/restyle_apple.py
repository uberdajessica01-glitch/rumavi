"""Troca o visual das telas para o estilo minimalista: branco, cinza claro, preto e azul neon.

Uso: python3 tools/restyle_apple.py src/*.dc.html
"""
import re, sys

NEON = '#0A6CFF'      # azul neon: ação, destaque, o que está em andamento
INK = '#1D1D1F'       # texto
BLACK = '#000000'     # títulos fortes, fundos escuros, o que já foi concluído
GRAY_BG = '#F5F5F7'   # cartões e seções claras
LINE = '#D2D2D7'      # divisórias
TRACK = '#E3E3E8'     # trilhos de barra, bolinhas vazias, chips
MUTED = '#86868B'     # texto secundário, riscado

FONT_LINK_OLD = 'https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;800&family=Instrument+Sans:wght@400;600&display=swap'
FONT_LINK_NEW = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap'
SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Text', system-ui, sans-serif"


def restyle(s):
    # fontes
    s = s.replace(FONT_LINK_OLD, FONT_LINK_NEW)
    s = s.replace(".h{font-family:'Bricolage Grotesque',system-ui,sans-serif;color:#16283F;margin:0}",
                  f".h{{font-family:{SANS};color:{BLACK};margin:0;letter-spacing:-0.025em}}")
    s = s.replace("font-family: 'Instrument Sans', system-ui, sans-serif", f"font-family: {SANS}")
    s = s.replace('font-weight: 800', 'font-weight: 700')

    # cartões: cinza claro, sem borda
    s = s.replace('.card{background:#FFFDF8;border:1.5px solid #E7DDCB;border-radius:20px;',
                  f'.card{{background:{GRAY_BG};border:0;border-radius:22px;')
    s = s.replace('.tk{background:#FAF5EC;border:1.5px solid #E7DDCB;',
                  f'.tk{{background:#FFFFFF;border:0;')
    s = s.replace('.nav a:hover{background:#E7DDCB}', f'.nav a:hover{{background:{GRAY_BG}}}')
    s = s.replace('.nav a{background:#E7DDCB}', f'.nav a{{background:{GRAY_BG}}}')
    s = s.replace('.nav a{flex:none;white-space:nowrap;background:#E7DDCB}', f'.nav a{{flex:none;white-space:nowrap;background:{GRAY_BG}}}')
    s = s.replace('.nav a{flex:none;background:#E7DDCB}', f'.nav a{{flex:none;background:{GRAY_BG}}}')
    s = s.replace('border: 1.5px solid #E7DDCB; border-radius: 20px', f'background: {GRAY_BG}; border-radius: 22px')
    s = s.replace('border: 1.5px solid #E7DDCB; border-radius: 24px', f'background: {GRAY_BG}; border-radius: 24px')
    s = s.replace('class="card" style="display: flex; flex-direction: column; gap: 10px; border-color: #16283F"',
                  'class="card" style="display: flex; flex-direction: column; gap: 10px"')
    # botões principais: pílula azul neon com texto branco
    s = re.sub(r'(<a class="btn[^"]*" href="[^"]*" style=")background: #16283F; color: #FAF5EC([^"]*">[^<]*<svg[^>]*><path [^>]*?stroke=")#E85B36',
               lambda m: f'{m.group(1)}background: {NEON}; color: #FFFFFF{m.group(2)}#FFFFFF', s)
    s = s.replace('.btn{display:inline-flex;align-items:center;gap:12px;min-height:52px;padding:0 22px;border-radius:14px;',
                  '.btn{display:inline-flex;align-items:center;gap:12px;min-height:52px;padding:0 26px;border-radius:980px;')
    s = s.replace('.btn:hover{transform:translateY(-1px)}', '.btn{transition:filter .2s}.btn:hover{filter:brightness(1.08)}')
    s = s.replace('border: 1.5px solid #16283F; color: #16283F">Ver como funciona', f'color: {NEON}">Ver como funciona ›')

    # divisórias e bordas finas
    s = re.sub(r'(\d+(?:\.\d+)?px) (solid|dashed) #E7DDCB', lambda m: f'{m.group(1)} {m.group(2)} {LINE if m.group(2) == "solid" and m.group(1) == "1px" else TRACK}', s)
    s = s.replace('1px solid #34465E', '1px solid #2C2C2E')
    s = s.replace('1.5px solid #34465E', '1.5px solid #3A3A3C')

    # concluído: preto; riscado em cinza
    s = s.replace('text-decoration-color: #6F8F73', f'text-decoration-color: {MUTED}; color: {MUTED}')
    s = s.replace('2px solid #6F8F73', f'2px solid {BLACK}')
    s = s.replace('1.5px dashed #6F8F73', f'1.5px dashed {LINE}')
    s = s.replace('#6F8F73', BLACK)

    # destaque e "agora": azul neon com brilho
    s = s.replace('background: #E85B36"></span>', f'background: {NEON}; box-shadow: 0 0 12px {NEON}"></span>')
    s = s.replace('border: 6px solid #E85B36', f'border: 6px solid {NEON}; box-shadow: 0 0 10px {NEON}')
    s = s.replace('#E85B36', NEON)

    # cores de fundo e texto
    s = s.replace('#F3EBDD', '#EEF4FF')
    s = s.replace('#34465E', '#3A3A3C')
    s = s.replace('#FFFDF8', '#FFFFFF')
    s = s.replace('#E7DDCB', TRACK)
    s = s.replace('#FAF5EC', '#FFFFFF')
    s = s.replace('#16283F', BLACK)
    s = s.replace('#2B2B2B', INK)
    # seção "Áreas" do site e bloco Método do painel: cinza claro em vez do trilho
    s = s.replace(f'<section id="areas" style="background: {TRACK}">', f'<section id="areas" style="background: {GRAY_BG}">')
    s = s.replace(f'grid-column: 1 / -1; background: {TRACK};', f'grid-column: 1 / -1; background: #FFFFFF; border: 1px solid {LINE};')
    s = s.replace(f'background: {TRACK}; color: {BLACK}; font-weight: 600; font-size: 15px; cursor: pointer; font-family: inherit">VC',
                  f'background: {GRAY_BG}; color: {BLACK}; font-weight: 600; font-size: 15px; cursor: pointer; font-family: inherit">VC')
    # textos que mencionavam cores antigas não existem; nada mais a trocar
    return s


if __name__ == '__main__':
    for path in sys.argv[1:]:
        src = open(path, encoding='utf-8').read()
        out = restyle(src)
        open(path, 'w', encoding='utf-8').write(out)
        left = re.findall(r'#(?:16283F|E85B36|6F8F73|FAF5EC|E7DDCB|2B2B2B|FFFDF8|34465E|F3EBDD)', out)
        print(path, 'cores antigas restantes:', len(left), '| Bricolage:', out.count('Bricolage'))
