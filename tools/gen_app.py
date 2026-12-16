"""Gera as telas do app Rumavi (painel e áreas) no visual minimalista, sem dados de exemplo.

Uso: python3 tools/gen_app.py   (escreve em src/)
Cada lista começa vazia; o que a pessoa adiciona fica salvo no navegador (localStorage, chave rumavi:<lista>).
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'src')

NEON = '#0A6CFF'
SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Text', system-ui, sans-serif"

NAV = [('Painel.dc.html', 'Meu dia', ''), ('SeteDias.dc.html', '7 dias', '/sete-dias'), ('Trabalho.dc.html', 'Trabalho', '/trabalho'),
       ('Financas.dc.html', 'Finanças', '/financas'), ('Estudo.dc.html', 'Estudo', '/estudo'),
       ('Saude.dc.html', 'Saúde', '/saude'), ('Casa.dc.html', 'Casa', '/casa'),
       ('Habitos.dc.html', 'Hábitos', '/habitos'), ('Metodo.dc.html', 'Método', '/metodo'), ('Historico.dc.html', 'Histórico', '/historico')]

CHECK = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5 L10 17 L19 7" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
XICON = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6 L18 18 M18 6 L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"></path></svg>'
ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 L17 7 M9 7 H17 V15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>'


def T(s, **kw):
    for k, v in kw.items():
        s = s.replace('[[' + k + ']]', str(v))
    return s


# ---------- blocos de interface ----------

def lista(name, title, placeholder, empty, hint=2):
    """Cartão com lista que começa vazia, campo para adicionar, marcar como feito e remover."""
    return T('''<section class="card">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"><h2 class="h" style="font-weight: 700; font-size: 21px">[[title]]</h2><span class="lbl">{{c_[[n]]}}</span></div>
<form class="add" onSubmit="{{add_[[n]]}}">
<label class="sr" for="add-[[n]]">[[title]]: novo item</label>
<input id="add-[[n]]" name="q" autocomplete="off" placeholder="[[ph]]">
<button type="submit" class="pill">Adicionar</button>
</form>
<sc-if value="{{e_[[n]]}}" hint-placeholder-val="{{true}}"><p class="empty">[[empty]]</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0">
<sc-for list="{{l_[[n]]}}" as="t" hint-placeholder-count="0">
<li style="display: flex; align-items: center; gap: 8px; border-top: 1px solid #D2D2D7">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}">
<sc-if value="{{t.done}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span><span class="lab done">{{t.label}}</span></sc-if>
<sc-if value="{{t.open}}" hint-placeholder-val="{{true}}"><span class="dot"></span><span class="lab">{{t.label}}</span></sc-if>
</button>
<button type="button" class="x" onClick="{{t.remove}}" aria-label="Remover {{t.label}}">[[x]]</button>
</li>
</sc-for>
</ul>
</section>''', n=name, title=title, ph=placeholder, empty=empty, check=CHECK, x=XICON)


def info(title, text, extra=''):
    return f'''<section class="card">
<h2 class="h" style="font-weight: 700; font-size: 21px">{title}</h2>
<p class="empty">{text}</p>{extra}
</section>'''


def stats(title, items, text=''):
    cells = ''.join(f'<div><p class="h" style="font-weight: 700; font-size: 34px; line-height: 1.1">{a}</p><p class="lbl" style="margin: 4px 0 0">{b}</p></div>' for a, b in items)
    t = f'<p class="empty">{text}</p>' if text else ''
    return f'''<section class="card">
<h2 class="h" style="font-weight: 700; font-size: 21px">{title}</h2>
<div style="display: grid; grid-template-columns: repeat({len(items)}, minmax(0, 1fr)); gap: 12px; margin-top: 16px">{cells}</div>{t}
</section>'''


def week_empty(title, text):
    bars = ''.join('<span style="height: 8px; border-radius: 8px; background: #E3E3E8"></span>' for _ in range(7))
    lab = ''.join(f'<span>{d}</span>' for d in 'STQQSSD')
    return f'''<section class="card">
<h2 class="h" style="font-weight: 700; font-size: 21px">{title}</h2>
<div aria-hidden="true" style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; align-items: end; height: 90px; margin-top: 16px">{bars}</div>
<div class="lbl" style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; text-align: center; margin-top: 6px">{lab}</div>
<p class="empty">{text}</p>
</section>'''


def semana_card(name, title):
    return f"""<section class="card">
<h2 class="h" style="font-weight: 700; font-size: 21px">{title}</h2>
<div aria-hidden="true" style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; align-items: end; height: 110px; margin-top: 16px"><sc-for list="{{{{sem_{name}}}}}" as="b" hint-placeholder-count="7"><div style="display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 6px; height: 100%"><span class="lbl" style="font-size: 12px">{{{{b.n}}}}</span><span style="{{{{b.style}}}}"></span></div></sc-for></div>
<div class="lbl" style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; text-align: center; margin-top: 6px"><sc-for list="{{{{sem_{name}}}}}" as="b" hint-placeholder-count="7"><span style="{{{{b.lstyle}}}}">{{{{b.dia}}}}</span></sc-for></div>
<p class="empty">{{{{semT_{name}}}}}</p>
</section>"""


def grid(*cards, min_w=320):
    return f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax({min_w}px, 1fr)); gap: 20px; align-items: start">' + '\n'.join(cards) + '</div>'


def col(*cards):
    return '<div style="display: flex; flex-direction: column; gap: 20px; min-width: 0">' + '\n'.join(cards) + '</div>'


AGUA = '''<section class="card">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"><h2 class="h" style="font-weight: 700; font-size: 21px">Água hoje</h2><span class="lbl">{{agua}} copos</span></div>
<div aria-hidden="true" style="display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 8px; margin-top: 16px"><sc-for list="{{cups}}" as="c" hint-placeholder-count="8"><span style="{{c.style}}"></span></sc-for></div>
<div style="display: flex; gap: 10px; margin-top: 16px">
<button type="button" onClick="{{dec}}" aria-label="Tirar um copo" class="ghost" style="width: 48px; padding: 0; font-size: 22px">−</button>
<button type="button" onClick="{{inc}}" class="pill" style="flex: 1; justify-content: center">Bebi um copo</button>
</div></section>'''

MEDS = '''<section class="card" style="grid-column: 1 / -1">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap"><h2 class="h" style="font-weight: 700; font-size: 21px">Medicamentos</h2><span class="lbl">{{medsLbl}}</span></div>
<form class="add" onSubmit="{{add_medicamentos}}">
<label class="sr" for="add-medicamentos">Medicamentos: novo item</label>
<input id="add-medicamentos" name="q" autocomplete="off" placeholder="Ex.: vitamina D, 1 cápsula">
<label class="sr" for="hora-medicamentos">Horário do lembrete (opcional)</label>
<input id="hora-medicamentos" name="hora" type="time" title="Horário do lembrete (opcional)" style="flex: 0 0 120px">
<button type="submit" class="pill">Cadastrar</button>
</form>
<sc-if value="{{e_medicamentos}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhum medicamento cadastrado. Cadastre uma vez e marque cada dia que tomar. A semana fica registrada e começa limpa toda segunda. Com horário, eu aviso no celular.</p></sc-if>
<sc-for list="{{meds}}" as="m" hint-placeholder-count="0">
<div style="border-top: 1px solid #D2D2D7; padding: 12px 0 14px">
<div style="display: flex; align-items: center; gap: 8px; justify-content: space-between"><span style="font-weight: 600; font-size: 16px; overflow-wrap: anywhere">{{m.label}}</span><span style="display: flex; align-items: center; gap: 6px"><sc-if value="{{m.temHora}}" hint-placeholder-val="{{false}}"><span class="badge">{{m.hora}}</span></sc-if><span class="lbl">{{m.count}}</span><button type="button" class="x" onClick="{{m.remove}}" aria-label="Remover {{m.label}}">@@X@@</button></span></div>
<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; margin-top: 8px">
<sc-for list="{{m.days}}" as="d" hint-placeholder-count="7"><button type="button" onClick="{{d.toggle}}" aria-pressed="{{d.pressed}}" aria-label="{{d.aria}}" style="{{d.style}}"><span style="font-size: 12px; font-weight: 600">{{d.wd}}</span><span style="{{d.mark}}">@@CHECK@@</span></button></sc-for>
</div></div>
</sc-for>
</section>'''.replace('@@X@@', XICON).replace('@@CHECK@@', CHECK)

ENERGIA = '''<section class="card" style="display: flex; flex-direction: column; gap: 12px">
<h2 class="h" style="font-weight: 700; font-size: 21px">Fechamento do dia</h2>
<label for="andou" style="font-weight: 600; font-size: 15px">O que andou hoje?</label>
<textarea id="andou" rows="3" placeholder="Duas linhas bastam." style="font: inherit; padding: 12px 16px; border: 1px solid #D2D2D7; border-radius: 12px; background: #FFFFFF; color: #1D1D1F; resize: vertical"></textarea>
<fieldset style="border: none; margin: 0; padding: 0">
<legend style="font-weight: 600; font-size: 15px; margin-bottom: 8px">Como está a sua energia?</legend>
<div style="display: flex; flex-wrap: wrap; gap: 8px"><sc-for list="{{energy}}" as="e" hint-placeholder-count="5"><button type="button" onClick="{{e.pick}}" aria-pressed="{{e.sel}}" style="{{e.style}}">{{e.label}}</button></sc-for></div>
</fieldset>
<p class="empty" style="margin: 0">Eu uso isso para entender em que horário você rende mais. Não é nota.</p>
</section>'''


# ---------- página ----------

HEAD = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Rumavi · [[title]]</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
.tema-sol{display:none}@media (max-width:520px){.sair{display:none !important}}html[data-tema=escuro] .tema-sol{display:block}html[data-tema=escuro] .tema-lua{display:none}
body{margin:0;background:#FFFFFF}
a{color:#0A6CFF}a:hover{color:#0050CC}
.h{font-family:[[sans]];color:#000000;margin:0;letter-spacing:-0.025em}
.card{background:#F5F5F7;border-radius:22px;padding:24px;box-sizing:border-box;min-width:0}
.lbl{font-size:13px;font-weight:600;color:#6E6E73}
.empty{margin:14px 0 0;color:#6E6E73;font-size:15px}
.nav a{display:flex;align-items:center;gap:10px;min-height:44px;padding:0 14px;border-radius:12px;text-decoration:none;font-weight:500;font-size:15px;white-space:nowrap;color:#1D1D1F}
.nav a:hover{background:#F5F5F7;color:#1D1D1F}
.nav a[aria-current]{background:#0A6CFF;color:#FFFFFF;box-shadow:0 4px 16px rgba(10,108,255,.35)}
.path{margin-left:auto;font-size:13px;opacity:.7}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.add{display:flex;gap:8px;margin-top:16px}
.add input{flex:1;min-width:0;min-height:44px;padding:0 16px;border-radius:12px;border:1px solid #D2D2D7;background:#FFFFFF;font:inherit;color:#1D1D1F}
.add input:focus,textarea:focus{outline:2px solid #0A6CFF;outline-offset:1px}
.pill{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 20px;border-radius:980px;border:0;background:#0A6CFF;color:#FFFFFF;font:inherit;font-weight:600;font-size:15px;cursor:pointer;text-decoration:none;box-shadow:0 4px 18px rgba(10,108,255,.35)}
.pill:hover{color:#FFFFFF;filter:brightness(1.08)}
.ghost{min-height:44px;padding:0 18px;border-radius:980px;border:1px solid #D2D2D7;background:#FFFFFF;color:#1D1D1F;font:inherit;font-weight:600;cursor:pointer}
.chk{flex:1;min-width:0;min-height:52px;display:flex;align-items:center;gap:14px;background:none;border:0;padding:8px 0;text-align:left;font:inherit;color:#1D1D1F;cursor:pointer}
.dot{flex:none;width:24px;height:24px;border-radius:50%;border:2px solid #C7C7CC;box-sizing:border-box;display:grid;place-items:center}
.dot.on{background:#0A6CFF;border-color:#0A6CFF;box-shadow:0 0 10px rgba(10,108,255,.55)}
.lab{overflow-wrap:anywhere}.lab.done{color:#6E6E73;text-decoration:line-through}
.x{flex:none;width:44px;height:44px;border:0;background:none;color:#6E6E73;cursor:pointer;border-radius:50%;display:grid;place-items:center}
.x:hover{background:#E8E8ED}
@media (max-width:760px){.side-foot{display:none}.nav{flex-direction:row !important;overflow-x:auto;margin:0 -24px;padding:0 24px 4px}.nav a{flex:none;background:#F5F5F7}.path{display:none}}
</style>
</helmet>
<div style="font-family: [[sans]]; color: #1D1D1F; background: #FFFFFF; font-size: 16px; line-height: 1.5; min-height: 100vh">
<header style="background: #000000">
<div style="max-width: 1320px; margin: 0 auto; padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; gap: 16px">
<a href="Painel.dc.html" style="display: flex; align-items: center; gap: 12px; text-decoration: none" aria-label="Rumavi, visão geral">
<svg width="34" height="34" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#FFFFFF"></rect><path d="M10 12 L18.5 28 L29.5 10.5" fill="none" stroke="#000000" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"></path><path d="M23 10.5 H29.5 V17" fill="none" stroke="#0A6CFF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>
<span class="h" style="font-weight: 700; font-size: 19px; letter-spacing: 0.06em; color: #FFFFFF">RUMA<span style="color: #3D8BFF">V</span>I</span>
</a>
<span style="display: flex; align-items: center; gap: 14px"><span style="color: #FFFFFF; font-size: 13px; font-weight: 600; opacity: .75">{{conta}}</span><button type="button" data-tema-btn aria-label="Mudar entre tema claro e escuro" title="Tema claro ou escuro" style="width: 36px; height: 36px; border-radius: 50%; border: 1px solid rgba(255,255,255,.35); background: transparent; color: #FFFFFF; display: grid; place-items: center; cursor: pointer; padding: 0"><svg class="tema-lua" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"></path></svg><svg class="tema-sol" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"></circle><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" stroke="currentColor" stroke-width="2" stroke-linecap="round"></path></svg></button><a href="/conta" aria-label="Minha conta" title="Minha conta" style="width: 36px; height: 36px; border-radius: 50%; border: 1px solid rgba(255,255,255,.35); color: #FFFFFF; display: grid; place-items: center"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="2"></circle><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"></path></svg></a><a href="/api/sair" class="sair" style="color: #FFFFFF; font-size: 14px; font-weight: 600; text-decoration: none; border: 1px solid rgba(255,255,255,.35); border-radius: 980px; padding: 6px 14px">Sair</a></span>
</div>
</header>
<div style="max-width: 1320px; margin: 0 auto; padding: 24px; display: flex; flex-wrap: wrap; gap: 28px; align-items: flex-start">
<aside style="flex: 1 1 210px; min-width: 0">
<nav class="nav" aria-label="Áreas" style="display: flex; flex-direction: column; gap: 2px">
[[nav]]
</nav>
<div class="side-foot" style="margin-top: 20px; padding: 16px 14px 0; border-top: 1px solid #D2D2D7">
<p class="lbl" style="margin: 0; font-weight: 400; line-height: 1.5">{{dadosTxt}}</p>
<button type="button" class="ghost" onClick="{{backup}}" style="margin-top: 12px; font-size: 14px">Fazer backup</button>
<label class="ghost" style="margin-top: 8px; font-size: 14px; display: inline-flex; align-items: center; cursor: pointer">Restaurar backup<input type="file" accept="application/json,.json" onChange="{{restore}}" style="display: none"></label>
</div>
</aside>
<main style="flex: 999 1 560px; min-width: 0; display: flex; flex-direction: column; gap: 24px">
[[main]]
</main>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":[[h]]}}'>
[[logic]]
</script>
</body>
</html>
'''

LOGIC = r'''class Component extends DCLogic {
  cfg() { return __CFG__; }
  constructor(props) {
    super(props);
    const c = this.cfg();
    const lists = {};
    (c.lists || []).forEach((n) => { lists[n] = this.load(n, []); });
    this.state = { tab: c.tabs ? c.tabs[0][0] : '', lists: lists, agua: this.load(this.aguaKey(), 0), energy: 0 };
  }
  load(k, d) { try { const v = window.localStorage.getItem((window.__rns || 'rumavi:') + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  save(k, v) { try { window.localStorage.setItem((window.__rns || 'rumavi:') + k, JSON.stringify(v)); } catch (e) {} }
  aguaKey() { const d = new Date(); return 'agua:' + d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  dadosTxt() { const m = window.__rumaviModo; return m === 'dono' ? 'Seus dados ficam salvos na sua conta e aparecem em qualquer aparelho.' : (m === 'demo' ? 'Demonstração. Nada daqui fica guardado.' : 'Seus dados ficam só neste navegador.'); }
  restore(e) {
    const f = e && e.target && e.target.files && e.target.files[0];
    if (!f) return;
    const ns = window.__rns || 'rumavi:';
    f.text().then((txt) => {
      const data = JSON.parse(txt);
      const ks = Object.keys(data).filter((k) => /^rumavi(-demo)?:/.test(k) && typeof data[k] === 'string');
      if (!ks.length) { window.alert('Esse arquivo não parece um backup do Rumavi.'); return; }
      if (!window.confirm('Restaurar ' + ks.length + ' registros deste backup? O que for igual aqui será substituído.')) return;
      ks.forEach((k) => window.localStorage.setItem(ns + k.replace(/^rumavi(-demo)?:/, ''), data[k]));
      window.location.reload();
    }).catch(() => window.alert('Não consegui ler esse arquivo.'));
  }
  backup() {
    try {
      const data = {};
      for (let i = 0; i < window.localStorage.length; i++) { const k = window.localStorage.key(i); if (k.indexOf(window.__rns || 'rumavi:') === 0) data[k] = window.localStorage.getItem(k); }
      const d = new Date();
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
      a.download = 'rumavi-backup-' + d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate() + '.json';
      document.body.appendChild(a); a.click(); a.remove();
    } catch (e) {}
  }
  setList(n, items) { this.save(n, items); this.setState({ lists: Object.assign({}, this.state.lists, { [n]: items }) }); }
  renderVals() {
    const c = this.cfg();
    const s = this.state || {};
    const out = {};
    out.backup = () => this.backup();
    out.restore = (e) => this.restore(e);
    out.dadosTxt = this.dadosTxt();
    out.conta = window.__rumaviModo === 'demo' ? 'Demonstração' : '';
    const now = new Date();
    const hoje = now.toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' });
    out.hoje = hoje.charAt(0).toUpperCase() + hoje.slice(1);
    const hr = now.getHours();
    out.saudacao = hr < 12 ? 'Bom dia.' : (hr < 18 ? 'Boa tarde.' : 'Boa noite.');
    if (c.tabs) {
      const base = 'min-height: 40px; padding: 0 18px; border-radius: 980px; border: 0; font: inherit; font-weight: 600; font-size: 15px; cursor: pointer; white-space: nowrap; ';
      out.tabs = c.tabs.map(([id, label]) => ({
        label: label,
        sel: s.tab === id ? 'true' : 'false',
        style: base + (s.tab === id ? 'background: #FFFFFF; color: #000000; box-shadow: 0 1px 4px rgba(0,0,0,.14)' : 'background: transparent; color: #1D1D1F'),
        pick: () => this.setState({ tab: id })
      }));
      c.tabs.forEach(([id], i) => { out['is' + i] = s.tab === id; });
    }
    (c.lists || []).forEach((n) => {
      const items = (s.lists && s.lists[n]) || [];
      const daily = (c.daily || []).indexOf(n) >= 0;
      const dk = n + ':' + this.aguaKey().slice(5);
      const tomados = daily ? this.load(dk, []) : null;
      const isDone = (t) => daily ? tomados.indexOf(t.id) >= 0 : !!t.done;
      out['l_' + n] = items.map((t) => ({
        label: t.label,
        done: isDone(t), open: !isDone(t), pressed: isDone(t) ? 'true' : 'false',
        toggle: daily
          ? () => { const cur = this.load(dk, []); this.save(dk, cur.indexOf(t.id) >= 0 ? cur.filter((x) => x !== t.id) : cur.concat([t.id])); this.setState({ tick: Date.now() }); }
          : () => this.setList(n, (this.state.lists[n] || []).map((x) => x.id === t.id ? Object.assign({}, x, { done: !x.done }) : x)),
        remove: () => this.setList(n, (this.state.lists[n] || []).filter((x) => x.id !== t.id))
      }));
      const feitos = items.filter(isDone).length;
      out['c_' + n] = items.length ? feitos + ' de ' + items.length + (daily ? ' hoje' : '') : 'vazio';
      out['e_' + n] = items.length === 0;
      out['add_' + n] = (e) => {
        if (e && e.preventDefault) e.preventDefault();
        const f = e && (e.currentTarget || e.target);
        const input = f && f.elements ? f.elements.q : null;
        const v = input ? String(input.value || '').trim() : '';
        if (!v) return;
        input.value = '';
        const item = { id: String(Date.now()), label: v, done: false };
        const hr = f.elements.hora;
        if (hr && /^\d{2}:\d{2}$/.test(hr.value)) { item.hora = hr.value; hr.value = ''; }
        this.setList(n, (this.state.lists[n] || []).concat([item]));
      };
    });
    // água
    const max = 8;
    const agua = s.agua || 0;
    out.agua = agua + ' de ' + max;
    const setAgua = (v) => { this.save(this.aguaKey(), v); this.setState({ agua: v }); };
    out.inc = () => setAgua(Math.min((this.state.agua || 0) + 1, max));
    out.dec = () => setAgua(Math.max((this.state.agua || 0) - 1, 0));
    out.cups = Array.from({ length: max }, (_, i) => ({ style: i < agua ? 'height: 40px; border-radius: 10px; background: #0A6CFF; box-shadow: 0 0 10px rgba(10,108,255,.5)' : 'height: 40px; border-radius: 10px; border: 2px solid #D2D2D7; box-sizing: border-box' }));
    // medicamentos: grade da semana, de segunda a domingo
    if ((c.lists || []).indexOf('medicamentos') >= 0) {
      const t0 = new Date(); t0.setHours(0, 0, 0, 0);
      const idx = (t0.getDay() + 6) % 7;
      const seg = new Date(t0); seg.setDate(t0.getDate() - idx);
      const dom = new Date(seg); dom.setDate(seg.getDate() + 6);
      const wk = 'meds:' + seg.getFullYear() + '-' + (seg.getMonth() + 1) + '-' + seg.getDate();
      const marks = this.load(wk, {});
      const meds = (s.lists && s.lists.medicamentos) || [];
      const wds = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'];
      const mes = (d) => d.toLocaleDateString('pt-BR', { month: 'long' });
      out.medsLbl = 'Semana de ' + seg.getDate() + (seg.getMonth() !== dom.getMonth() ? ' de ' + mes(seg) : '') + ' a ' + dom.getDate() + ' de ' + mes(dom);
      if (meds.length) out.medsLbl += ' · ' + meds.filter((m) => (marks[m.id] || []).indexOf(idx) >= 0).length + ' de ' + meds.length + ' hoje';
      out.meds = meds.map((m) => {
        const got = marks[m.id] || [];
        return {
          label: m.label, hora: m.hora || '', temHora: !!m.hora,
          count: got.length + (got.length === 1 ? ' dia' : ' dias'),
          remove: () => this.setList('medicamentos', (this.state.lists.medicamentos || []).filter((x) => x.id !== m.id)),
          days: wds.map((wd, i) => {
            const on = got.indexOf(i) >= 0, fut = i > idx, today = i === idx;
            const dd = new Date(seg); dd.setDate(seg.getDate() + i);
            return {
              wd: wd,
              pressed: on ? 'true' : 'false',
              aria: m.label + ', ' + wd + ' ' + dd.getDate() + (on ? ', tomado' : ', não tomado'),
              style: 'min-height: 58px; padding: 6px 0; border-radius: 12px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; font: inherit; cursor: ' + (fut ? 'default' : 'pointer') + '; ' +
                (on ? 'background: #0A6CFF; color: #FFFFFF; border: 1px solid #0A6CFF; box-shadow: 0 0 10px rgba(10,108,255,.45)'
                    : 'background: #FFFFFF; color: ' + (today ? '#0A6CFF' : '#6E6E73') + '; border: ' + (today ? '2px solid #0A6CFF' : '1px solid #D2D2D7')) +
                (fut ? '; opacity: .4' : ''),
              mark: 'display: grid; place-items: center; height: 16px; visibility: ' + (on ? 'visible' : 'hidden'),
              toggle: () => {
                if (fut) return;
                const all = this.load(wk, {});
                const cur = all[m.id] || [];
                all[m.id] = cur.indexOf(i) >= 0 ? cur.filter((x) => x !== i) : cur.concat([i]);
                this.save(wk, all);
                this.setState({ tick: Date.now() });
              }
            };
          })
        };
      });
    }
    // semana da saúde: sono e exercício vêm do Meu dia
    if (c.semana) {
      const t0 = new Date(); t0.setHours(12, 0, 0, 0);
      const idx = (t0.getDay() + 6) % 7;
      const nomes = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'];
      const pad = (n) => String(n).padStart(2, '0');
      const dias = nomes.map((_, i) => { const d = new Date(t0); d.setDate(t0.getDate() - idx + i); return d; });
      const reg = dias.map((d) => this.load('dia:' + d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()), {}) || {});
      const mins = reg.map((r) => r.sono ? r.sono.h * 60 + (r.sono.m || 0) : 0);
      const ex = reg.map((r) => !!r.exercicio);
      const barra = (on, h, i) => 'display: block; width: 100%; max-width: 40px; height: ' + h + 'px; border-radius: 10px; background: ' + (on ? (i === idx ? '#0A6CFF; box-shadow: 0 0 12px rgba(10,108,255,.5)' : '#1D1D1F') : '#E3E3E8');
      const lab = (i) => 'white-space: pre-line; line-height: 1.3' + (i === idx ? '; color: #0A6CFF; font-weight: 600' : '');
      out.sem_sono = mins.map((m, i) => ({ n: m ? Math.floor(m / 60) + 'h' + (m % 60 ? pad(m % 60) : '') : '', style: barra(!!m, m ? Math.max(12, Math.round(m / 600 * 80)) : 6, i), dia: nomes[i] + '\n' + dias[i].getDate(), lstyle: lab(i) }));
      const comSono = mins.filter((m) => m);
      const media = comSono.length ? Math.round(comSono.reduce((a, b) => a + b, 0) / comSono.length) : 0;
      out.semT_sono = comSono.length ? 'Média de ' + Math.floor(media / 60) + 'h' + (media % 60 ? ' ' + media % 60 + 'min' : '') + ' nas noites registradas. O sono é registrado no Meu dia.' : 'Sem registro de sono nesta semana. O sono é registrado no Meu dia.';
      out.sem_treino = ex.map((on, i) => ({ n: on ? '✓' : '', style: barra(on, on ? 60 : 6, i), dia: nomes[i] + '\n' + dias[i].getDate(), lstyle: lab(i) }));
      const nEx = ex.filter((x) => x).length;
      out.semT_treino = nEx ? nEx + (nEx === 1 ? ' dia' : ' dias') + ' com exercício nesta semana.' : 'Nenhum exercício marcado nesta semana. Marque em Meu dia.';
    }
    // energia
    out.energy = ['Baixa', 'Média baixa', 'Média', 'Boa', 'Alta'].map((label, i) => ({
      label: label,
      sel: s.energy === i + 1 ? 'true' : 'false',
      style: 'min-height: 44px; padding: 0 16px; border-radius: 980px; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; ' + (s.energy === i + 1 ? 'background: #0A6CFF; color: #FFFFFF; border: 1px solid #0A6CFF' : 'background: #FFFFFF; color: #1D1D1F; border: 1px solid #D2D2D7'),
      pick: () => this.setState({ energy: i + 1 })
    }));
    // resumos do painel, lidos do que foi salvo em cada área
    (c.summaries || []).forEach((m) => {
      let n = 0;
      if (m.list === 'agua') { n = this.load(this.aguaKey(), 0); }
      else {
        const items = this.load(m.list, []);
        n = m.mode === 'open' ? items.filter((t) => !t.done).length : items.length;
      }
      out[m.key] = n === 0 ? m.zero : (n === 1 ? m.one : m.many.replace('{n}', n));
      out[m.key + '_n'] = String(n);
    });
    return out;
  }
}'''


def nav(active):
    out = []
    for f, label, path in NAV:
        p = f'<span class="path">{path}</span>' if path else ''
        cur = ' aria-current="page"' if f == active else ''
        out.append(f'<a href="{f}"{cur}>{label} {p}</a>')
    return '\n'.join(out)


def heading(area, h1, sub, right=''):
    crumb = f'<p class="lbl" style="margin: 0 0 6px"><a href="Painel.dc.html" style="color: #6E6E73">Painel</a> / {area}</p>' if area else '<p class="lbl" style="margin: 0 0 6px">{{hoje}}</p>'
    r = f'<p class="lbl" style="margin: 0">{right}</p>' if right else ''
    return f'''<div>
{crumb}
<div style="display: flex; flex-wrap: wrap; gap: 8px 32px; align-items: end; justify-content: space-between">
<h1 class="h" style="font-weight: 700; font-size: clamp(34px, 4.4vw, 52px); line-height: 1.05">{h1}</h1>{r}
</div>
<p style="margin: 10px 0 0; max-width: 640px; color: #6E6E73; font-size: 17px">{sub}</p>
</div>'''


def tabs_block(area, panels):
    seg = f'''<div role="tablist" aria-label="Partes de {area}" style="display: inline-flex; gap: 2px; background: #F5F5F7; border-radius: 980px; padding: 4px; align-self: flex-start; max-width: 100%; overflow-x: auto; box-sizing: border-box">
<sc-for list="{{{{tabs}}}}" as="tab" hint-placeholder-count="3"><button type="button" role="tab" aria-selected="{{{{tab.sel}}}}" onClick="{{{{tab.pick}}}}" style="{{{{tab.style}}}}">{{{{tab.label}}}}</button></sc-for>
</div>'''
    blocks = ''.join(f'<sc-if value="{{{{is{i}}}}}" hint-placeholder-val="{{{{{"true" if i == 0 else "false"}}}}}">\n{p}\n</sc-if>\n' for i, p in enumerate(panels))
    return seg + '\n' + blocks


def page(file, title, main, cfg, h):
    logic = LOGIC.replace('__CFG__', json.dumps(cfg, ensure_ascii=False))
    return T(HEAD, title=title, sans=SANS, nav=nav(file), main=main, logic=logic, h=h)


PAGES = []


def area(file, name, h1, sub, right, tabs, panels, lists, h, semana=False):
    main = heading(name, h1, sub, right) + '\n' + tabs_block(name, panels)
    cfg = dict(tabs=tabs, lists=lists, semana=semana)
    PAGES.append((file, name, page(file, name, main, cfg, h), h))


# ---------- Painel ----------
SUMS = [
    dict(key='s_trab', list='tarefas', mode='open', zero='Nenhuma tarefa ainda', one='1 tarefa aberta', many='{n} tarefas abertas'),
    dict(key='s_fin', list='contas', mode='open', zero='Nenhuma conta cadastrada', one='1 conta a pagar', many='{n} contas a pagar'),
    dict(key='s_est', list='cursos', mode='all', zero='Nenhum curso cadastrado', one='1 curso', many='{n} cursos'),
    dict(key='s_sau', list='agua', mode='all', zero='0 de 8 copos de água hoje', one='1 de 8 copos de água hoje', many='{n} de 8 copos de água hoje'),
    dict(key='s_casa', list='rotina', mode='open', zero='Nenhuma tarefa da casa', one='1 tarefa da casa', many='{n} tarefas da casa'),
    dict(key='s_hab', list='habitos', mode='all', zero='Nenhum hábito escolhido', one='1 hábito', many='{n} hábitos'),
    dict(key='s_met', list='blocos', mode='all', zero='Nenhum bloco no dia', one='1 bloco no dia', many='{n} blocos no dia'),
]
cards = ''
for f, label, key, what in [('Trabalho.dc.html', 'Trabalho', 's_trab', 'Tarefas, projetos e reuniões.'), ('Financas.dc.html', 'Finanças', 's_fin', 'Contas, mês e metas.'),
                            ('Estudo.dc.html', 'Estudo', 's_est', 'Cursos, revisões e sessões.'), ('Saude.dc.html', 'Saúde', 's_sau', 'Água, medicamentos e consultas.'),
                            ('Casa.dc.html', 'Casa', 's_casa', 'Rotina, compras e consertos.'), ('Habitos.dc.html', 'Hábitos', 's_hab', 'Poucos, acompanhados dia a dia.'),
                            ('Metodo.dc.html', 'Método', 's_met', 'Seu plano do dia e da semana.')]:
    cards += f'''<a href="{f}" class="card" style="display: flex; flex-direction: column; gap: 6px; text-decoration: none; color: #1D1D1F">
<span class="lbl">{label}</span>
<span class="h" style="font-weight: 700; font-size: 22px; line-height: 1.2">{{{{{key}}}}}</span>
<span style="font-size: 15px; color: #6E6E73">{what}</span>
<span style="margin-top: 8px; color: #0A6CFF; font-weight: 600; font-size: 15px">Abrir ›</span>
</a>'''
painel_main = heading('', '{{saudacao}}', 'Seu dia, seu trabalho e seus estudos num lugar só. Tudo começa vazio e ganha forma conforme você usa.') + '\n' + tabs_block('Painel', [
    grid(lista('prioridades', 'Hoje, até três coisas', 'Ex.: terminar o relatório', 'Nada definido para hoje. Escolha no máximo três coisas que importam.'),
         lista('agenda', 'Agenda do dia', 'Ex.: 14h reunião com a equipe', 'Agenda vazia. Anote os compromissos fixos do dia.')),
    grid(lista('tarefas', 'Tarefas', 'Ex.: responder o cliente', 'Nenhuma tarefa ainda. Anote a primeira e eu separo o que é de hoje.'),
         lista('projetos', 'Projetos', 'Ex.: relatório trimestral', 'Nenhum projeto ainda. Um projeto é tudo que leva mais de uma semana.')),
    grid(lista('cursos', 'Cursos', 'Ex.: análise de dados', 'Nenhum curso cadastrado.'),
         lista('sessoes', 'Próximas sessões', 'Ex.: qui 16h, 50 min', 'Nenhuma sessão marcada.')),
]) + f'''
<h2 class="h" style="font-weight: 700; font-size: 26px; margin-top: 8px">Minhas áreas</h2>
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px">{cards}</div>'''
PAGES.append(('Painel.dc.html', 'Painel', page('Painel.dc.html', 'Painel', painel_main, dict(tabs=[['dia', 'Dia'], ['trabalho', 'Trabalho'], ['estudos', 'Estudos']], lists=['prioridades', 'agenda', 'tarefas', 'projetos', 'cursos', 'sessoes'], summaries=SUMS), 1200), 1200))

# ---------- Método (o antigo Órbita: Dia, Trabalho, Estudo) ----------
area('Metodo.dc.html', 'Método', 'Meu plano', 'O dia, o trabalho e o estudo, do jeito que você montar. Se algo não couber, a gente ajusta no domingo.', 'Semana atual',
     [['dia', 'Dia'], ['trabalho', 'Trabalho'], ['estudo', 'Estudo']],
     [grid(col(lista('prioridades', 'Três prioridades', 'Ex.: fechar a proposta', 'Nenhuma prioridade ainda. Três já é bastante.'), ENERGIA),
           lista('blocos', 'Blocos do dia', 'Ex.: 9h foco no relatório, 90 min', 'Nenhum bloco ainda. Comece por um bloco de foco no horário em que você rende mais.')),
      grid(lista('foco', 'Blocos de foco da semana', 'Ex.: seg 9h, 90 min', 'Nenhum bloco planejado. Dois por dia útil é um bom começo.'),
           info('Como funciona', 'Cada bloco tem um assunto só e um horário fixo. No domingo eu olho com você quais aconteceram.')),
      grid(lista('sessoes', 'Sessões de estudo', 'Ex.: qui 16h, módulo 1', 'Nenhuma sessão marcada.'),
           info('Dica', 'Sessões curtas e no mesmo horário funcionam melhor do que uma longa no fim de semana.'))],
     ['prioridades', 'blocos', 'foco', 'sessoes'], 1100)

area('Trabalho.dc.html', 'Trabalho', 'Trabalho', 'Tarefas, projetos e reuniões num lugar só.', '',
     [['tarefas', 'Tarefas'], ['projetos', 'Projetos'], ['reunioes', 'Reuniões']],
     [grid(lista('tarefas', 'Tarefas', 'Ex.: responder o cliente', 'Nenhuma tarefa ainda. Anote a primeira e eu separo o que é de hoje.'),
           stats('Foco da semana', [('0', 'blocos feitos'), ('0h', 'de foco')], 'Os números aparecem quando você fizer o primeiro bloco de foco.')),
      grid(lista('projetos', 'Projetos', 'Ex.: relatório trimestral', 'Nenhum projeto ainda. Um projeto é tudo que leva mais de uma semana.')),
      grid(lista('reunioes', 'Reuniões', 'Ex.: qui 10h, conversa com o cliente', 'Nenhuma reunião marcada.'),
           lista('pauta', 'Pauta da próxima', 'Ex.: prazo da proposta', 'Sem pauta ainda.'))],
     ['tarefas', 'projetos', 'reunioes', 'pauta'], 950)

area('Financas.dc.html', 'Finanças', 'Finanças', 'O que entrou, o que saiu e o que vence. Sem planilha para preencher do zero.', '',
     [['mes', 'Mês'], ['contas', 'Contas'], ['metas', 'Metas']],
     [grid(stats('Este mês', [('R$ 0', 'entrou'), ('R$ 0', 'saiu'), ('R$ 0', 'sobrou')], 'Cadastre a sua renda e as contas fixas para eu montar o mês.'),
           info('Categorias', 'Nenhuma categoria ainda. Começo com moradia, mercado, transporte e lazer, e você ajusta.')),
      grid(lista('contas', 'Contas do mês', 'Ex.: internet, dia 20', 'Nenhuma conta cadastrada. Eu aviso antes de cada vencimento.')),
      grid(lista('metas', 'Metas', 'Ex.: reserva de emergência', 'Nenhuma meta ainda.'),
           info('Uma meta por vez', 'Uma meta com prazo e valor por mês anda mais do que três metas soltas.'))],
     ['contas', 'metas'], 950)

area('Estudo.dc.html', 'Estudo', 'Estudo', 'Cursos, revisões e horas de estudo. O ritmo é o que cabe na sua semana.', '',
     [['cursos', 'Cursos'], ['revisoes', 'Revisões'], ['agenda', 'Agenda']],
     [grid(lista('cursos', 'Cursos', 'Ex.: análise de dados', 'Nenhum curso cadastrado.'),
           info('Um de cada vez', 'Se tiver mais de um, eu ajudo a escolher qual vem primeiro e qual espera.')),
      grid(lista('revisoes', 'Fila de revisão', 'Ex.: módulo 1, sábado', 'Nada para revisar ainda.'),
           info('Como eu marco', 'Revisar no dia seguinte, depois de uma semana e depois de um mês.')),
      grid(week_empty('Horas de estudo', '0h nesta semana. As barras aparecem conforme você estuda.'),
           lista('sessoes', 'Próximas sessões', 'Ex.: qui 16h, 50 min', 'Nenhuma sessão marcada.'))],
     ['cursos', 'revisoes', 'sessoes'], 950)

area('Saude.dc.html', 'Saúde', 'Saúde', 'Água, medicamentos, movimento e consultas. Eu acompanho, você decide o ritmo.', '',
     [['hoje', 'Hoje'], ['semana', 'Semana'], ['consultas', 'Consultas']],
     [col(MEDS, grid(AGUA, lista('movimento', 'Movimento', 'Ex.: caminhada de 30 min', 'Nada planejado hoje. Pode ser só uma caminhada.'))),
      grid(semana_card('sono', 'Sono da semana'), semana_card('treino', 'Exercício na semana')),
      grid(lista('consultas', 'Consultas e exames', 'Ex.: dentista, dia 22 às 10h', 'Nenhuma consulta marcada.'))],
     ['medicamentos', 'movimento', 'consultas'], 1250, semana=True)

area('Casa.dc.html', 'Casa', 'Casa', 'Tarefas da casa, lista de compras e o que precisa de conserto.', '',
     [['rotina', 'Rotina'], ['compras', 'Compras'], ['manutencao', 'Manutenção']],
     [grid(lista('rotina', 'Tarefas da casa', 'Ex.: trocar a roupa de cama, sábado', 'Nenhuma tarefa ainda.')),
      grid(lista('compras', 'Lista de compras', 'Ex.: café', 'Lista vazia.')),
      grid(lista('manutencao', 'O que precisa de conserto', 'Ex.: torneira da cozinha', 'Nada para consertar. Ótimo.'))],
     ['rotina', 'compras', 'manutencao'], 900)

area('Habitos.dc.html', 'Hábitos', 'Hábitos', 'Poucos hábitos, acompanhados dia a dia. Sem cobrança e sem ranking.', '',
     [['hoje', 'Hoje'], ['semana', 'Semana'], ['sobre', 'Como funciona']],
     [grid(lista('habitos', 'Hábitos de hoje', 'Ex.: ler 10 páginas', 'Nenhum hábito escolhido. Comece por um só.'),
           stats('Sequência', [('0', 'dias seguidos')], 'A contagem começa no primeiro dia marcado.')),
      grid(week_empty('Esta semana', 'Os pontos aparecem quando você marcar o primeiro hábito.')),
      grid(info('Quatro já é bastante', 'Antes de criar outro hábito, vale pausar um. Se um dia falhar, tudo bem. Eu conto a semana, não o dia.'))],
     ['habitos'], 900)


if __name__ == '__main__':
    for file, name, html, h in PAGES:
        if file in ('Painel.dc.html', 'Trabalho.dc.html', 'Estudo.dc.html', 'Historico.dc.html', 'Habitos.dc.html', 'Financas.dc.html', 'Casa.dc.html', 'Metodo.dc.html'):
            continue  # feitas por tools/gen_orbita.py
        from palette_orbita import apply as _pal
        open(os.path.join(OUT, file), 'w', encoding='utf-8').write(_pal(html))
        print(file, len(html))
