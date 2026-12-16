"""Gera as telas Meu dia (Painel), Trabalho e Estudo do Rumavi, seguindo a ideia do Órbita.

Uso: python3 tools/gen_orbita.py   (escreve em src/; rode depois de tools/gen_app.py)
Tudo começa vazio. Os dados ficam no navegador (localStorage, prefixo rumavi:).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_app import T, HEAD, SANS, nav, CHECK, XICON, ARROW, OUT  # noqa: E402

EXTRA_CSS = '''.row{display:flex;align-items:center;gap:8px;border-top:1px solid #D2D2D7}
.badge{flex:none;font-size:12px;font-weight:600;color:#0050CC;background:#E6EEFF;border-radius:980px;padding:3px 10px}
.field{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.field input{width:100%;box-sizing:border-box}
.chip{min-height:40px;padding:0 16px;border-radius:980px;border:1px solid #D2D2D7;background:#FFFFFF;color:#1D1D1F;font:inherit;font-size:15px;font-weight:500;cursor:pointer}
.chip.on{background:#0A6CFF;border-color:#0A6CFF;color:#FFFFFF;box-shadow:0 4px 14px rgba(10,108,255,.35)}
.chip.dash{border-style:dashed;color:#6E6E73}
.toggle{min-height:52px;display:flex;align-items:center;gap:12px;padding:0 16px;border-radius:14px;border:0;background:#FFFFFF;font:inherit;color:#1D1D1F;cursor:pointer;text-align:left}
.stat{background:#F5F5F7;border-radius:980px;padding:10px 18px;font-size:14px;color:#1D1D1F;white-space:nowrap}
.stat b{font-size:18px;margin-right:4px}
.track{height:6px;border-radius:6px;background:#E3E3E8;overflow:hidden}
.fill{height:6px;border-radius:6px;background:#0A6CFF;box-shadow:0 0 10px rgba(10,108,255,.6)}
.bars{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px;align-items:end;height:160px;margin-top:16px}
.bar{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:6px;height:100%;font-size:12px;color:#6E6E73;text-align:center}
.icon{width:44px;height:44px;border-radius:50%;border:0;background:#FFFFFF;color:#1D1D1F;display:grid;place-items:center;cursor:pointer}
'''

PREV = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 L8 12 L15 19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
NEXT = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5 L16 12 L9 19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
REFRESH = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.6M20 4v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
FLAG = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4h11l-2 4 2 4H5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'

TASKROW = '''<li class="row">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}">
<sc-if value="{{t.done}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span><span class="lab done">{{t.label}}</span></sc-if>
<sc-if value="{{t.open}}" hint-placeholder-val="{{true}}"><span class="dot"></span><span class="lab">{{t.label}}</span></sc-if>
<sc-if value="{{t.alta}}" hint-placeholder-val="{{false}}"><span class="badge">Alta</span></sc-if>
</button>
<button type="button" class="x" onClick="{{t.remove}}" aria-label="Remover {{t.label}}">[[x]]</button>
</li>'''.replace('[[check]]', CHECK).replace('[[x]]', XICON)

SESSROW = '''<li class="row" style="min-height: 52px"><span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{x.tema}}</span><span style="font-weight: 600">{{x.min}}</span>
<button type="button" class="x" onClick="{{x.remove}}" aria-label="Remover {{x.tema}}">[[x]]</button></li>'''.replace('[[x]]', XICON)

BARS = '''<div class="bars" aria-hidden="true"><sc-for list="{{[[list]]}}" as="b" hint-placeholder-count="7"><div class="bar"><span>{{b.n}}</span><span style="{{b.style}}"></span><span style="{{b.lstyle}}">{{b.dia}}</span></div></sc-for></div>'''

BASE_JS = r'''
  load(k, d) { try { const v = window.localStorage.getItem((window.__rns || 'rumavi:') + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  save(k, v) { try { window.localStorage.setItem((window.__rns || 'rumavi:') + k, JSON.stringify(v)); } catch (e) {} }
  bump() { this.setState({ v: (this.state.v || 0) + 1 }); }
  key(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  dayOf(off) { const d = new Date(); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() + off); return d; }
  week(base) { const d = new Date(base); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() - ((d.getDay() + 6) % 7)); return Array.from({ length: 7 }, (_, i) => { const x = new Date(d); x.setDate(d.getDate() + i); return x; }); }
  weekLabel(w) { const a = w[0], b = w[6]; const m = (x) => x.toLocaleDateString('pt-BR', { month: 'long' }); return a.getMonth() === b.getMonth() ? 'Semana de ' + a.getDate() + ' a ' + b.getDate() + ' de ' + m(b) : 'Semana de ' + a.getDate() + ' de ' + m(a) + ' a ' + b.getDate() + ' de ' + m(b); }
  cap(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  fmtMin(m) { m = Math.round(m || 0); const h = Math.floor(m / 60), r = m % 60; return h ? h + 'h' + (r ? ' ' + r + 'min' : '') : r + ' min'; }
  plural(n, um, varios, zero) { return n === 0 ? zero : (n === 1 ? um : varios.replace('{n}', n)); }
  tasks() { const hoje = this.key(this.dayOf(0)); return this.load('tarefas', []).map((t) => t.date ? t : Object.assign({}, t, { date: hoje })); }
  setTasks(l) { this.save('tarefas', l); this.bump(); }
  sessions() { return this.load('estudos', []); }
  setSessions(l) { this.save('estudos', l); this.bump(); }
  form(e) { if (e && e.preventDefault) e.preventDefault(); return e && (e.currentTarget || e.target); }
  taskVM(t) {
    return { label: t.label, alta: !!t.alta, done: !!t.done, open: !t.done, pressed: t.done ? 'true' : 'false',
      toggle: () => this.setTasks(this.tasks().map((x) => x.id === t.id ? Object.assign({}, x, { done: !x.done, doneAt: !x.done ? this.key(this.dayOf(0)) : null }) : x)),
      remove: () => this.setTasks(this.tasks().filter((x) => x.id !== t.id)) };
  }
  barsFor(days, values, fmt) {
    const max = Math.max(1, ...values);
    const hoje = this.key(this.dayOf(0));
    const nomes = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'];
    return days.map((d, i) => {
      const isHoje = this.key(d) === hoje;
      const h = values[i] ? Math.max(10, Math.round(values[i] / max * 110)) : 6;
      return { n: fmt ? fmt(values[i]) : String(values[i]), dia: nomes[i] + '\n' + d.getDate(),
        style: 'display: block; width: 100%; max-width: 44px; height: ' + h + 'px; border-radius: 10px; background: ' + (isHoje ? '#0A6CFF; box-shadow: 0 0 12px rgba(10,108,255,.55)' : (values[i] ? '#1D1D1F' : '#D2D2D7')),
        lstyle: 'white-space: pre-line; line-height: 1.3' + (isHoje ? '; color: #0A6CFF; font-weight: 600' : '') };
    });
  }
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
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
      a.download = 'rumavi-backup-' + this.key(new Date()) + '.json';
      document.body.appendChild(a); a.click(); a.remove();
    } catch (e) {}
  }
'''


def page(file, title, main, logic, h):
    html = T(HEAD, title=title, sans=SANS, nav=nav(file), main=main, logic=logic, h=h)
    return html.replace('@media (max-width:760px){', EXTRA_CSS + '@media (max-width:760px){', 1)


def head_row(left, right):
    return f'''<div style="display: flex; flex-wrap: wrap; gap: 16px 24px; align-items: flex-end; justify-content: space-between">
<div style="min-width: 0">{left}</div>
<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center">{right}</div>
</div>'''


def card(title, body, link='', extra_style=''):
    l = f'<a href="{link[0]}" style="font-size: 15px; font-weight: 600; text-decoration: none">{link[1]}</a>' if link else ''
    return f'''<section class="card" style="{extra_style}">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"><h2 class="h" style="font-weight: 700; font-size: 21px">{title}</h2>{l}</div>
{body}
</section>'''


def two_cols(left, right, lw='1 1 360px', rw='1 1 360px'):
    return f'''<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">
<div style="flex: {lw}; min-width: 0; display: flex; flex-direction: column; gap: 20px">{left}</div>
<div style="flex: {rw}; min-width: 0; display: flex; flex-direction: column; gap: 20px">{right}</div>
</div>'''


def tile(label, hole):
    return f'<div class="card" style="padding: 18px 20px"><p class="lbl" style="margin: 0">{label}</p><p class="h" style="font-weight: 700; font-size: 30px; margin-top: 8px; line-height: 1.1">{{{{{hole}}}}}</p></div>'


QUOTES = [
    ['É preciso ter ainda um caos dentro de si para dar à luz uma estrela dançante.', 'Friedrich Nietzsche', 'Assim falou Zaratustra'],
    ['Não é que tenhamos pouco tempo, mas desperdiçamos muito.', 'Sêneca', 'Sobre a brevidade da vida'],
    ['O que ela quer da gente é coragem.', 'Guimarães Rosa', 'Grande Sertão: Veredas'],
    ['Para ser grande, sê inteiro: nada teu exagera ou exclui.', 'Fernando Pessoa', 'Odes de Ricardo Reis'],
    ['Liberdade é pouco. O que eu desejo ainda não tem nome.', 'Clarice Lispector', 'Perto do Coração Selvagem'],
    ['Você tem poder sobre a sua mente, não sobre os acontecimentos.', 'Marco Aurélio', 'Meditações'],
    ['Tudo vale a pena se a alma não é pequena.', 'Fernando Pessoa', 'Mensagem'],
]

# ======================= MEU DIA (Painel) =======================
AREAS = [('Trabalho.dc.html', 'Trabalho', 's_trab'), ('Estudo.dc.html', 'Estudo', 's_est'), ('Financas.dc.html', 'Finanças', 's_fin'),
         ('Saude.dc.html', 'Saúde', 's_sau'), ('Casa.dc.html', 'Casa', 's_casa'), ('Habitos.dc.html', 'Hábitos', 's_hab'), ('Metodo.dc.html', 'Método', 's_met')]
areas_html = ''.join(f'''<a href="{f}" class="card" style="display: flex; flex-direction: column; gap: 6px; padding: 20px; text-decoration: none; color: #1D1D1F">
<span class="lbl">{n}</span><span style="font-weight: 600; font-size: 17px">{{{{{k}}}}}</span><span style="color: #0A6CFF; font-weight: 600; font-size: 15px">Abrir ›</span></a>''' for f, n, k in AREAS)

dia_top = head_row(
    f'''<div style="display: inline-flex; align-items: center; gap: 4px; background: #F5F5F7; border-radius: 980px; padding: 2px">
<button type="button" class="x" onClick="{{{{prev}}}}" aria-label="Dia anterior" style="color: #1D1D1F">{PREV}</button>
<span style="font-size: 15px; font-weight: 500; padding: 0 4px">{{{{dataLabel}}}}</span>
<button type="button" class="x" onClick="{{{{next}}}}" aria-label="Próximo dia" style="color: #1D1D1F">{NEXT}</button>
</div>
<h1 class="h" style="font-weight: 700; font-size: clamp(36px, 4.6vw, 56px); line-height: 1.05; margin-top: 12px">{{{{weekday}}}}</h1>''',
    '''<div class="card" style="padding: 14px 18px; min-width: 220px; border-radius: 18px"><p style="margin: 0 0 8px; font-size: 14px"><b>{{registros}}</b> registros do dia</p><div class="track"><div class="fill" style="{{regStyle}}"></div></div></div>
<button type="button" class="ghost" onClick="{{plan}}">{{planLabel}}</button>''')

quote = f'''<section aria-label="Citação do dia" style="flex: 2 1 420px; min-width: 0; background: #000000; color: #FFFFFF; border-radius: 24px; padding: 28px; display: flex; flex-direction: column; gap: 18px; box-sizing: border-box">
<div style="display: flex; justify-content: space-between; align-items: center; gap: 12px"><span style="font-size: 13px; font-weight: 600; color: #3D8BFF">Citação do dia</span>
<button type="button" class="icon" onClick="{{{{nextQuote}}}}" aria-label="Outra citação" style="background: #1D1D1F; color: #FFFFFF">{REFRESH}</button></div>
<p style="margin: 0; font-size: clamp(22px, 2.4vw, 30px); line-height: 1.3; font-weight: 500; letter-spacing: -0.015em">“{{{{qText}}}}”</p>
<p style="margin: auto 0 0; font-size: 14px; color: #A1A1A6"><b style="color: #FFFFFF; font-weight: 600">{{{{qAuthor}}}}</b> · {{{{qWork}}}}</p>
</section>'''
tiles = f'''<div style="flex: 1 1 300px; min-width: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">
{tile('Refeições', 'mealsTile')}{tile('Sono', 'sonoTile')}{tile('Tarefas pendentes', 'tarefasTile')}{tile('Estudos', 'estudosTile')}
</div>'''

refeicoes = card('Refeições', '''<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 16px">
<sc-for list="{{meals}}" as="m" hint-placeholder-count="4"><button type="button" class="toggle" onClick="{{m.toggle}}" aria-pressed="{{m.pressed}}">
<sc-if value="{{m.on}}" hint-placeholder-val="{{false}}"><span class="dot on">''' + CHECK + '''</span></sc-if><sc-if value="{{m.off}}" hint-placeholder-val="{{true}}"><span class="dot"></span></sc-if>{{m.label}}</button></sc-for>
</div>''').replace('</h2>', '</h2><span class="lbl">{{mealsCount}}</span>', 1)

sono = card('Sono', '''<form class="add" onSubmit="{{saveSono}}" style="align-items: flex-end">
<div class="field"><label class="lbl" for="sono-h">Horas</label><input id="sono-h" name="h" type="number" min="0" max="24" inputmode="numeric" placeholder="7"></div>
<div class="field"><label class="lbl" for="sono-m">Minutos</label><input id="sono-m" name="m" type="number" min="0" max="59" inputmode="numeric" placeholder="30"></div>
<button type="submit" class="pill">Salvar</button>
</form>
<p class="empty">{{sonoText}}</p>''').replace('</h2>', '</h2><span class="lbl">noite anterior</span>', 1)

lazer = card('Lazer e exercício', '''<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px">
<sc-for list="{{lazer}}" as="c" hint-placeholder-count="4"><button type="button" class="{{c.cls}}" onClick="{{c.toggle}}" aria-pressed="{{c.pressed}}">{{c.label}}</button></sc-for>
<sc-if value="{{notAddingLazer}}" hint-placeholder-val="{{true}}"><button type="button" class="chip dash" onClick="{{openLazer}}">+ Outro</button></sc-if>
</div>
<sc-if value="{{addingLazer}}" hint-placeholder-val="{{false}}"><form class="add" onSubmit="{{addLazer}}"><label class="sr" for="add-lazer">Nova atividade de lazer</label><input id="add-lazer" name="q" autocomplete="off" placeholder="Ex.: violão"><button type="submit" class="pill">Adicionar</button></form></sc-if>
<div style="border-top: 1px solid #D2D2D7; margin-top: 18px; padding-top: 14px">
<button type="button" class="toggle" onClick="{{toggleEx}}" aria-pressed="{{exPressed}}">
<sc-if value="{{exOn}}" hint-placeholder-val="{{false}}"><span class="dot on">''' + CHECK + '''</span></sc-if><sc-if value="{{exOff}}" hint-placeholder-val="{{true}}"><span class="dot"></span></sc-if>Me exercitei hoje</button>
</div>''')

trab_dia = card('Trabalho', '''<form class="add" onSubmit="{{addTask}}"><label class="sr" for="add-tarefa-dia">Nova tarefa para o dia</label><input id="add-tarefa-dia" name="q" autocomplete="off" placeholder="Nova tarefa para o dia"><button type="submit" class="pill">Adicionar</button></form>
<sc-if value="{{noTasks}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma tarefa para este dia.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{dayTasks}}" as="t" hint-placeholder-count="0">''' + TASKROW + '''</sc-for></ul>''', ('Trabalho.dc.html', 'Ver tudo'))

est_dia = card('Estudos', '''<form class="add" onSubmit="{{addSession}}" style="align-items: flex-end">
<div class="field" style="flex: 2 1 0"><label class="lbl" for="tema-dia">Tema</label><input id="tema-dia" name="tema" autocomplete="off" placeholder="Ex.: Direito Constitucional"></div>
<div class="field"><label class="lbl" for="min-dia">Minutos</label><input id="min-dia" name="min" type="number" min="1" inputmode="numeric" placeholder="30"></div>
<button type="submit" class="pill">Registrar</button>
</form>
<sc-if value="{{noSessions}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhum estudo registrado neste dia.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{daySessions}}" as="x" hint-placeholder-count="0">''' + SESSROW + '''</sc-for></ul>''', ('Estudo.dc.html', 'Abrir cronômetro'))

notas = card('Notas do dia', '''<label class="sr" for="nota">Notas do dia</label>
<textarea id="nota" data-v="{{notaKey}}" onBlur="{{saveNota}}" rows="5" placeholder="Uma ideia, um lembrete, algo para guardar." style="width: 100%; box-sizing: border-box; margin-top: 14px; font: inherit; padding: 14px 16px; border: 1px solid #D2D2D7; border-radius: 14px; background: #FFFFFF; color: #1D1D1F; resize: vertical">{{nota}}</textarea>''')

dia_main = '\n'.join([
    dia_top,
    f'<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: stretch">{quote}{tiles}</div>',
    two_cols(refeicoes + sono + lazer, trab_dia + est_dia + notas),
    '<h2 class="h" style="font-weight: 700; font-size: 26px; margin-top: 12px">Minhas áreas</h2>',
    f'<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px">{areas_html}</div>',
])

DIA_JS = r'''class Component extends DCLogic {
  constructor(props) { super(props); this.state = { off: 0, q: 0, addingLazer: false, v: 0 }; }
''' + BASE_JS + r'''
  quotes() { return __QUOTES__; }
  renderVals() {
    const s = this.state || {};
    const out = { backup: () => this.backup(), restore: (e) => this.restore(e), conta: window.__rumaviModo === 'demo' ? 'Demonstração' : '', dadosTxt: this.dadosTxt() };
    const off = s.off || 0;
    const d = this.dayOf(off);
    const k = this.key(d);
    const hojeK = this.key(this.dayOf(0));
    const DEF = { refeicoes: {}, sono: null, lazer: [], exercicio: false, nota: '' };
    const dia = Object.assign({}, DEF, this.load('dia:' + k, {}));
    const setDia = (patch, silent) => { const cur = Object.assign({}, DEF, this.load('dia:' + k, {})); this.save('dia:' + k, Object.assign(cur, patch)); if (!silent) this.bump(); };
    // data
    const pre = off === 0 ? 'Hoje, ' : (off === -1 ? 'Ontem, ' : (off === 1 ? 'Amanhã, ' : ''));
    out.dataLabel = pre + d.toLocaleDateString('pt-BR', { day: 'numeric', month: 'long', year: 'numeric' });
    out.weekday = this.cap(d.toLocaleDateString('pt-BR', { weekday: 'long' }));
    out.prev = () => this.setState({ off: off - 1 });
    out.next = () => this.setState({ off: off + 1 });
    out.planLabel = off === 1 ? 'Voltar para hoje' : 'Planejar amanhã';
    out.plan = () => this.setState({ off: off === 1 ? 0 : 1 });
    // citação
    const Q = this.quotes();
    const doy = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 86400000);
    const qi = (doy + (s.q || 0)) % Q.length;
    out.qText = Q[qi][0]; out.qAuthor = Q[qi][1]; out.qWork = Q[qi][2];
    out.nextQuote = () => this.setState({ q: (s.q || 0) + 1 });
    // refeições
    const MEALS = [['cafe', 'Café da manhã'], ['almoco', 'Almoço'], ['lanche', 'Lanche'], ['jantar', 'Jantar']];
    out.meals = MEALS.map(([id, label]) => { const on = !!dia.refeicoes[id]; return { label: label, on: on, off: !on, pressed: on ? 'true' : 'false', toggle: () => setDia({ refeicoes: Object.assign({}, dia.refeicoes, { [id]: !on }) }) }; });
    const nMeals = MEALS.filter(([id]) => dia.refeicoes[id]).length;
    out.mealsCount = nMeals + ' de 4';
    out.mealsTile = nMeals + '/4';
    // sono
    out.sonoTile = dia.sono ? dia.sono.h + 'h' + (dia.sono.m ? String(dia.sono.m).padStart(2, '0') : '') : '0h';
    out.sonoText = dia.sono ? 'Registrado: ' + this.fmtMin(dia.sono.h * 60 + dia.sono.m) + ' de sono.' : 'Quanto você dormiu na noite anterior?';
    out.saveSono = (e) => { const f = this.form(e); const h = parseInt(f.elements.h.value, 10) || 0; const m = parseInt(f.elements.m.value, 10) || 0; if (!h && !m) return; f.elements.h.value = ''; f.elements.m.value = ''; setDia({ sono: { h: Math.min(h, 24), m: Math.min(m, 59) } }); };
    // tarefas do dia (hoje também mostra as atrasadas)
    const doDia = this.tasks().filter((t) => t.date === k || (off === 0 && !t.done && t.date < hojeK));
    out.dayTasks = doDia.map((t) => this.taskVM(t));
    out.noTasks = doDia.length === 0;
    out.tarefasTile = String(doDia.filter((t) => !t.done).length);
    out.addTask = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (!v) return; f.elements.q.value = ''; this.setTasks(this.tasks().concat([{ id: String(Date.now()), label: v, date: k, alta: false, done: false }])); };
    // estudos do dia
    const ses = this.sessions().filter((x) => x.date === k);
    out.daySessions = ses.map((x) => ({ tema: x.tema, min: this.fmtMin(x.min), remove: () => this.setSessions(this.sessions().filter((y) => y.id !== x.id)) }));
    out.noSessions = ses.length === 0;
    out.estudosTile = this.fmtMin(ses.reduce((a, x) => a + x.min, 0));
    out.addSession = (e) => { const f = this.form(e); const tema = String(f.elements.tema.value || '').trim(); const min = parseInt(f.elements.min.value, 10) || 0; if (!tema || !min) return; f.elements.tema.value = ''; f.elements.min.value = ''; this.setSessions(this.sessions().concat([{ id: String(Date.now()), tema: tema, min: min, date: k }])); };
    // lazer e exercício
    const opts = this.load('lazerOpcoes', ['Leitura', 'Caminhada', 'Música', 'Cozinhar']);
    out.lazer = opts.map((o) => { const on = dia.lazer.indexOf(o) >= 0; return { label: o, cls: on ? 'chip on' : 'chip', pressed: on ? 'true' : 'false', toggle: () => setDia({ lazer: on ? dia.lazer.filter((x) => x !== o) : dia.lazer.concat([o]) }) }; });
    out.addingLazer = !!s.addingLazer; out.notAddingLazer = !s.addingLazer;
    out.openLazer = () => this.setState({ addingLazer: true });
    out.addLazer = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (v && opts.indexOf(v) < 0) this.save('lazerOpcoes', opts.concat([v])); this.setState({ addingLazer: false }); };
    out.exOn = !!dia.exercicio; out.exOff = !dia.exercicio; out.exPressed = dia.exercicio ? 'true' : 'false';
    out.toggleEx = () => setDia({ exercicio: !dia.exercicio });
    // notas
    out.nota = dia.nota || ''; out.notaKey = k;
    out.saveNota = (e) => { const el = e && (e.currentTarget || e.target); if (el) setDia({ nota: el.value }, true); };
    // registros do dia: 4 refeições, sono, lazer, exercício e nota
    const reg = nMeals + (dia.sono ? 1 : 0) + (dia.lazer.length ? 1 : 0) + (dia.exercicio ? 1 : 0) + (dia.nota && dia.nota.trim() ? 1 : 0);
    out.registros = reg + ' de 8';
    out.regStyle = 'width: ' + Math.round(reg / 8 * 100) + '%';
    // resumos das áreas
    const abertas = this.tasks().filter((t) => !t.done).length;
    out.s_trab = this.plural(abertas, '1 tarefa pendente', '{n} tarefas pendentes', 'Nenhuma tarefa');
    const semana = this.week(this.dayOf(0)).map((x) => this.key(x));
    const minSem = this.sessions().filter((x) => semana.indexOf(x.date) >= 0).reduce((a, x) => a + x.min, 0);
    out.s_est = minSem ? this.fmtMin(minSem) + ' nesta semana' : 'Nada nesta semana';
    const hj = this.dayOf(0);
    const ym = hj.getFullYear() + '-' + String(hj.getMonth() + 1).padStart(2, '0');
    const pagas = this.load('fin:pagas:' + ym, []);
    const contas = (this.load('fin:contas', null) || this.load('contas', [])).filter((c) => pagas.indexOf(c.id) < 0).length;
    out.s_fin = this.plural(contas, '1 conta a pagar no mês', '{n} contas a pagar no mês', 'Nenhuma conta a pagar');
    out.s_sau = this.load('agua:' + hj.getFullYear() + '-' + (hj.getMonth() + 1) + '-' + hj.getDate(), 0) + ' de 8 copos de água';
    const seg = this.week(hj)[0];
    const mkS = seg.getFullYear() + '-' + (seg.getMonth() + 1) + '-' + seg.getDate();
    const idxH = (hj.getDay() + 6) % 7;
    const cm = this.load('casa:' + mkS, {});
    const rot = (this.load('casa:rotina', null) || []).filter((t) => t.dias.indexOf(idxH) >= 0 && (cm[t.id] || []).indexOf(idxH) < 0).length;
    out.s_casa = this.plural(rot, '1 tarefa da casa hoje', '{n} tarefas da casa hoje', 'Nada pendente hoje');
    const habs = this.load('habitos', []);
    const hm = this.load('hab:' + mkS, {});
    out.s_hab = habs.length ? habs.filter((h) => (hm[h.id] || []).indexOf(idxH) >= 0).length + ' de ' + habs.length + ' hábitos hoje' : 'Nenhum hábito';
    const sd = (this.load('sete', { dias: {} }).dias) || {};
    const nf = Object.keys(sd).filter((n) => sd[n] && sd[n].feito).length;
    out.s_met = nf >= 7 ? 'Plano pronto' : (nf ? 'Rumavi de 7 dias: ' + nf + ' de 7' : 'Comece o Rumavi de 7 dias');
    return out;
  }
}'''
import json  # noqa: E402
DIA_JS = DIA_JS.replace('__QUOTES__', json.dumps(QUOTES, ensure_ascii=False))

# ======================= TRABALHO =======================
trab_top = head_row(
    '''<span style="display: inline-block; background: #F5F5F7; border-radius: 980px; padding: 8px 16px; font-size: 14px; font-weight: 500">{{weekLabel}}</span>
<h1 class="h" style="font-weight: 700; font-size: clamp(36px, 4.6vw, 56px); line-height: 1.05; margin-top: 12px">Trabalho</h1>''',
    '''<span class="stat"><b>{{nPend}}</b>{{lPend}}</span><span class="stat"><b>{{nFeitas}}</b>{{lFeitas}}</span><span class="stat"><b>{{nAlta}}</b>prioridade alta</span>''')

trab_add = f'''<form class="card" onSubmit="{{{{addTask}}}}" style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 14px; border-radius: 24px">
<label class="sr" for="add-tarefa">O que precisa ser feito?</label>
<input id="add-tarefa" name="q" autocomplete="off" placeholder="O que precisa ser feito?" style="flex: 1 1 240px; min-width: 0; min-height: 48px; padding: 0 18px; border-radius: 14px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F">
<div role="group" aria-label="Quando" style="display: inline-flex; gap: 2px; background: #E8E8ED; border-radius: 980px; padding: 4px">
<sc-for list="{{{{whens}}}}" as="w" hint-placeholder-count="3"><button type="button" onClick="{{{{w.pick}}}}" aria-pressed="{{{{w.sel}}}}" style="{{{{w.style}}}}">{{{{w.label}}}}</button></sc-for>
</div>
<button type="button" class="{{{{altaCls}}}}" onClick="{{{{toggleAlta}}}}" aria-pressed="{{{{altaPressed}}}}" style="display: inline-flex; align-items: center; gap: 6px; min-height: 44px">{FLAG} Alta</button>
<button type="submit" class="pill" style="min-height: 48px">Adicionar</button>
</form>'''

groups = '''<sc-for list="{{groups}}" as="g" hint-placeholder-count="3">
<section class="card">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap"><h2 class="h" style="font-weight: 700; font-size: 21px">{{g.title}}</h2><span class="lbl">{{g.meta}}</span></div>
<sc-if value="{{g.empty}}" hint-placeholder-val="{{true}}"><p class="empty">{{g.emptyText}}</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{g.items}}" as="t" hint-placeholder-count="0">''' + TASKROW + '''</sc-for></ul>
</section>
</sc-for>'''

semana_card = card('Esta semana', BARS.replace('[[list]]', 'bars') + '<p class="empty">Tarefas marcadas para cada dia. Hoje aparece em azul.</p>')
feitas_card = card('Concluídas', '''<sc-if value="{{noneDone}}" hint-placeholder-val="{{true}}"><p class="empty">Nada concluído nesta semana ainda.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{doneList}}" as="t" hint-placeholder-count="0"><li class="row" style="min-height: 44px"><span class="dot on" style="width: 20px; height: 20px">''' + CHECK + '''</span><span style="overflow-wrap: anywhere">{{t.label}}</span></li></sc-for></ul>''')

trab_main = '\n'.join([trab_top, trab_add, two_cols(groups, semana_card + feitas_card, '2 1 460px', '1 1 300px')])

TRAB_JS = r'''class Component extends DCLogic {
  constructor(props) { super(props); this.state = { when: 'hoje', alta: false, v: 0 }; }
''' + BASE_JS + r'''
  renderVals() {
    const s = this.state || {};
    const out = { backup: () => this.backup(), restore: (e) => this.restore(e), conta: window.__rumaviModo === 'demo' ? 'Demonstração' : '', dadosTxt: this.dadosTxt() };
    const days = this.week(this.dayOf(0));
    const keys = days.map((d) => this.key(d));
    out.weekLabel = this.weekLabel(days);
    const kH = this.key(this.dayOf(0)), kA = this.key(this.dayOf(1)), kFim = keys[6];
    const all = this.tasks();
    // adicionar
    const W = [['hoje', 'Hoje'], ['amanha', 'Amanhã'], ['semana', 'Esta semana']];
    const base = 'min-height: 40px; padding: 0 14px; border-radius: 980px; border: 0; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; white-space: nowrap; ';
    out.whens = W.map(([id, label]) => ({ label: label, sel: s.when === id ? 'true' : 'false', style: base + (s.when === id ? 'background: #FFFFFF; color: #000000; box-shadow: 0 1px 4px rgba(0,0,0,.14)' : 'background: transparent; color: #1D1D1F'), pick: () => this.setState({ when: id }) }));
    out.altaCls = s.alta ? 'chip on' : 'chip';
    out.altaPressed = s.alta ? 'true' : 'false';
    out.toggleAlta = () => this.setState({ alta: !s.alta });
    out.addTask = (e) => {
      const f = this.form(e); const input = f.elements.q; const v = String(input.value || '').trim(); if (!v) return; input.value = '';
      const date = s.when === 'hoje' ? kH : (s.when === 'amanha' ? kA : (kFim > kA ? kFim : kA));
      this.setTasks(this.tasks().concat([{ id: String(Date.now()), label: v, date: date, alta: !!s.alta, done: false }]));
    };
    // grupos
    const dname = (k) => { const p = k.split('-'); const d = new Date(+p[0], +p[1] - 1, +p[2]); return d.toLocaleDateString('pt-BR', { weekday: 'long' }).split('-')[0] + ', ' + d.getDate(); };
    const pend = (l) => { const n = l.filter((t) => !t.done).length; return n === 1 ? '1 pendente' : n + ' pendentes'; };
    const gHoje = all.filter((t) => t.date === kH || (t.date < kH && !t.done));
    const gAm = all.filter((t) => t.date === kA);
    const gSem = all.filter((t) => t.date > kA && t.date <= kFim);
    const gDep = all.filter((t) => t.date > kFim && t.date !== kA);
    const order = (l) => l.slice().sort((a, b) => (!!a.done - !!b.done) || (!!b.alta - !!a.alta));
    const groups = [
      { title: 'Hoje', meta: dname(kH) + ' · ' + pend(gHoje), list: gHoje, emptyText: 'Nada para hoje. Adicione acima.' },
      { title: 'Amanhã', meta: dname(kA) + ' · ' + pend(gAm), list: gAm, emptyText: 'Nada marcado para amanhã.' },
      { title: 'Ainda nesta semana', meta: 'até ' + dname(kFim) + ' · ' + pend(gSem), list: gSem, emptyText: 'Nada para o resto da semana.' }
    ];
    if (gDep.length) groups.push({ title: 'Mais adiante', meta: pend(gDep), list: gDep, emptyText: '' });
    out.groups = groups.map((g) => ({ title: g.title, meta: g.meta, empty: g.list.length === 0, emptyText: g.emptyText, items: order(g.list).map((t) => this.taskVM(t)) }));
    // números
    const doneWeek = all.filter((t) => t.done && keys.indexOf(t.doneAt || t.date) >= 0);
    out.nPend = all.filter((t) => !t.done).length;
    out.nFeitas = doneWeek.length;
    out.nAlta = all.filter((t) => !t.done && t.alta).length;
    out.lPend = out.nPend === 1 ? 'pendente' : 'pendentes';
    out.lFeitas = out.nFeitas === 1 ? 'concluída' : 'concluídas';
    out.doneList = doneWeek.map((t) => ({ label: t.label }));
    out.noneDone = doneWeek.length === 0;
    out.bars = this.barsFor(days, keys.map((k) => all.filter((t) => t.date === k).length));
    return out;
  }
}'''

# ======================= ESTUDOS =======================
est_top = head_row(
    '''<span style="display: inline-block; background: #F5F5F7; border-radius: 980px; padding: 8px 16px; font-size: 14px; font-weight: 500">{{weekLabel}}</span>
<h1 class="h" style="font-weight: 700; font-size: clamp(36px, 4.6vw, 56px); line-height: 1.05; margin-top: 12px">Estudos</h1>''',
    '''<div class="card" style="padding: 14px 18px; min-width: 260px; border-radius: 18px">
<div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 8px"><p style="margin: 0; font-size: 14px">Meta da semana: <b>{{metaTxt}}</b></p>
<span style="display: inline-flex; gap: 4px"><button type="button" class="x" onClick="{{metaMenos}}" aria-label="Diminuir a meta em 1 hora" style="width: 32px; height: 32px; background: #FFFFFF; color: #1D1D1F">−</button><button type="button" class="x" onClick="{{metaMais}}" aria-label="Aumentar a meta em 1 hora" style="width: 32px; height: 32px; background: #FFFFFF; color: #1D1D1F">+</button></span></div>
<div class="track"><div class="fill" style="{{metaStyle}}"></div></div></div>''')

crono = f'''<section class="card" style="flex: 2 1 460px; min-width: 0; display: flex; flex-direction: column; gap: 18px">
<div style="display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap"><h2 class="h" style="font-weight: 700; font-size: 21px">Cronômetro</h2>
<div role="group" aria-label="Modo" style="display: inline-flex; gap: 2px; background: #E8E8ED; border-radius: 980px; padding: 4px"><sc-for list="{{{{modos}}}}" as="m" hint-placeholder-count="3"><button type="button" onClick="{{{{m.pick}}}}" aria-pressed="{{{{m.sel}}}}" style="{{{{m.style}}}}">{{{{m.label}}}}</button></sc-for></div></div>
<div style="display: flex; flex-wrap: wrap; gap: 20px 28px; align-items: center">
<p role="timer" aria-live="off" class="h" style="font-weight: 600; font-size: clamp(64px, 8vw, 104px); line-height: 1; font-variant-numeric: tabular-nums; letter-spacing: -0.04em; {{{{relStyle}}}}">{{{{relogio}}}}</p>
<div style="flex: 1 1 240px; min-width: 0; display: flex; flex-direction: column; gap: 10px">
<label class="sr" for="tema-timer">O que você está estudando?</label>
<input id="tema-timer" autocomplete="off" placeholder="O que você está estudando?" onBlur="{{{{setTema}}}}" style="min-height: 48px; padding: 0 16px; border-radius: 14px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F">
<div style="display: flex; gap: 8px; flex-wrap: wrap">
<button type="button" class="pill" onClick="{{{{startStop}}}}" style="flex: 1 1 120px; justify-content: center; min-height: 48px">{{{{startLabel}}}}</button>
<button type="button" class="ghost" onClick="{{{{concluir}}}}" style="min-height: 48px">Concluir</button>
<button type="button" class="icon" onClick="{{{{reset}}}}" aria-label="Zerar o cronômetro" style="width: 48px; height: 48px">{REFRESH}</button>
</div></div></div>
<p class="empty" style="margin: 0">Ao terminar um foco, a sessão entra sozinha no registro de hoje.</p>
</section>'''
est_tiles = f'''<div style="flex: 1 1 240px; min-width: 0; display: flex; flex-direction: column; gap: 12px">{tile('Hoje', 'tHoje')}{tile('Na semana', 'tSemana')}{tile('Sequência', 'tSeq')}</div>'''

por_dia = card('Minutos por dia', BARS.replace('[[list]]', 'bars'), extra_style='flex: 3 1 420px')
por_materia = card('Por matéria', '''<sc-if value="{{noMat}}" hint-placeholder-val="{{true}}"><p class="empty">Aparece quando você registrar a primeira sessão da semana.</p></sc-if>
<ul style="list-style: none; margin: 12px 0 0; padding: 0; display: flex; flex-direction: column; gap: 14px"><sc-for list="{{materias}}" as="m" hint-placeholder-count="0"><li><div style="display: flex; justify-content: space-between; gap: 12px; font-size: 15px; margin-bottom: 6px"><span style="overflow-wrap: anywhere">{{m.tema}}</span><b style="font-weight: 600; white-space: nowrap">{{m.min}}</b></div><div class="track"><div class="fill" style="{{m.style}}"></div></div></li></sc-for></ul>''', extra_style='flex: 2 1 300px')
sessoes = card('Sessões de hoje', '''<sc-if value="{{noSes}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma sessão hoje.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{sesHoje}}" as="x" hint-placeholder-count="0">''' + SESSROW + '''</sc-for></ul>
<form class="add" onSubmit="{{addSession}}" style="align-items: flex-end; border-top: 1px solid #D2D2D7; padding-top: 16px">
<div class="field" style="flex: 3 1 0"><label class="lbl" for="tema-manual">Registrar sessão manualmente</label><input id="tema-manual" name="tema" autocomplete="off" placeholder="Tema"></div>
<div class="field"><label class="lbl" for="min-manual">Minutos</label><input id="min-manual" name="min" type="number" min="1" inputmode="numeric" placeholder="30"></div>
<button type="submit" class="pill">Registrar</button>
</form>''')

est_main = '\n'.join([
    est_top,
    f'<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: stretch">{crono}{est_tiles}</div>',
    f'<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">{por_dia}{por_materia}</div>',
    sessoes,
])

EST_JS = r'''class Component extends DCLogic {
  constructor(props) { super(props); this.state = { modo: 'f25', restante: 1500, rodando: false, fim: 0, tema: '', v: 0 }; }
''' + BASE_JS + r'''
  modos() { return { f25: { label: 'Foco 25', sec: 1500, foco: true }, f50: { label: 'Foco 50', sec: 3000, foco: true }, p5: { label: 'Pausa 5', sec: 300, foco: false } }; }
  componentDidMount() {
    this.timer = setInterval(() => {
      if (!this.state.rodando) return;
      const r = Math.max(0, Math.round((this.state.fim - Date.now()) / 1000));
      if (r <= 0) this.concluir(); else if (r !== this.state.restante) this.setState({ restante: r });
    }, 500);
  }
  componentWillUnmount() { clearInterval(this.timer); }
  restanteAgora() { return this.state.rodando ? Math.max(0, Math.round((this.state.fim - Date.now()) / 1000)) : this.state.restante; }
  concluir() {
    const m = this.modos()[this.state.modo];
    const usados = Math.round((m.sec - this.restanteAgora()) / 60);
    if (m.foco && usados > 0) {
      const tema = String(this.state.tema || '').trim() || 'Sem tema';
      this.save('estudos', this.sessions().concat([{ id: String(Date.now()), tema: tema, min: usados, date: this.key(this.dayOf(0)) }]));
    }
    this.setState({ rodando: false, restante: m.sec, v: (this.state.v || 0) + 1 });
  }
  renderVals() {
    const s = this.state || {};
    const out = { backup: () => this.backup(), restore: (e) => this.restore(e), conta: window.__rumaviModo === 'demo' ? 'Demonstração' : '', dadosTxt: this.dadosTxt() };
    const M = this.modos();
    const days = this.week(this.dayOf(0));
    const keys = days.map((d) => this.key(d));
    const kH = this.key(this.dayOf(0));
    out.weekLabel = this.weekLabel(days);
    // cronômetro
    const base = 'min-height: 40px; padding: 0 14px; border-radius: 980px; border: 0; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; white-space: nowrap; ';
    out.modos = Object.keys(M).map((id) => ({ label: M[id].label, sel: s.modo === id ? 'true' : 'false', style: base + (s.modo === id ? 'background: #0A6CFF; color: #FFFFFF; box-shadow: 0 4px 14px rgba(10,108,255,.35)' : 'background: transparent; color: #1D1D1F'), pick: () => { if (!this.state.rodando) this.setState({ modo: id, restante: M[id].sec }); } }));
    const r = s.restante;
    out.relogio = String(Math.floor(r / 60)).padStart(2, '0') + ':' + String(r % 60).padStart(2, '0');
    out.relStyle = s.rodando ? 'color: #0A6CFF; text-shadow: 0 0 24px rgba(10,108,255,.35)' : '';
    out.startLabel = s.rodando ? 'Pausar' : (r < M[s.modo].sec ? 'Continuar' : 'Iniciar');
    out.startStop = () => { if (this.state.rodando) this.setState({ rodando: false, restante: this.restanteAgora() }); else this.setState({ rodando: true, fim: Date.now() + this.state.restante * 1000 }); };
    out.concluir = () => this.concluir();
    out.reset = () => this.setState({ rodando: false, restante: M[this.state.modo].sec });
    out.setTema = (e) => { const el = e && (e.currentTarget || e.target); if (el) this.setState({ tema: el.value }); };
    // números
    const all = this.sessions();
    const minDia = (k) => all.filter((x) => x.date === k).reduce((a, x) => a + x.min, 0);
    const porDia = keys.map(minDia);
    const semana = porDia.reduce((a, b) => a + b, 0);
    out.tHoje = this.fmtMin(minDia(kH));
    out.tSemana = this.fmtMin(semana);
    let seq = 0; let d = this.dayOf(0); if (!minDia(kH)) d = this.dayOf(-1);
    while (minDia(this.key(d)) > 0) { seq++; d = new Date(d); d.setDate(d.getDate() - 1); }
    out.tSeq = seq === 1 ? '1 dia' : seq + ' dias';
    const meta = this.load('metaSemana', 600);
    out.metaTxt = this.fmtMin(semana) + ' de ' + this.fmtMin(meta);
    out.metaStyle = 'width: ' + Math.min(100, Math.round(semana / meta * 100)) + '%';
    out.metaMenos = () => { this.save('metaSemana', Math.max(60, meta - 60)); this.bump(); };
    out.metaMais = () => { this.save('metaSemana', meta + 60); this.bump(); };
    out.bars = this.barsFor(days, porDia);
    // por matéria
    const mat = {};
    all.filter((x) => keys.indexOf(x.date) >= 0).forEach((x) => { mat[x.tema] = (mat[x.tema] || 0) + x.min; });
    const lista = Object.keys(mat).sort((a, b) => mat[b] - mat[a]);
    const maxM = Math.max(1, ...lista.map((t) => mat[t]));
    out.materias = lista.map((t) => ({ tema: t, min: this.fmtMin(mat[t]), style: 'width: ' + Math.round(mat[t] / maxM * 100) + '%' }));
    out.noMat = lista.length === 0;
    // sessões de hoje
    const hoje = all.filter((x) => x.date === kH);
    out.sesHoje = hoje.map((x) => ({ tema: x.tema, min: this.fmtMin(x.min), remove: () => this.setSessions(this.sessions().filter((y) => y.id !== x.id)) }));
    out.noSes = hoje.length === 0;
    out.addSession = (e) => { const f = this.form(e); const tema = String(f.elements.tema.value || '').trim(); const min = parseInt(f.elements.min.value, 10) || 0; if (!tema || !min) return; f.elements.tema.value = ''; f.elements.min.value = ''; this.setSessions(this.sessions().concat([{ id: String(Date.now()), tema: tema, min: min, date: kH }])); };
    return out;
  }
}'''


# ======================= HISTÓRICO =======================
hist_top = head_row(
    """<div style="display: inline-flex; align-items: center; gap: 4px; background: #F5F5F7; border-radius: 980px; padding: 4px">
<button type="button" class="icon" onClick="{{prev}}" aria-label="Semana anterior" style="width: 36px; height: 36px">‹</button>
<span style="font-size: 14px; font-weight: 500; padding: 0 6px">{{weekLabel}}</span>
<button type="button" class="icon" onClick="{{next}}" aria-label="Semana seguinte" style="{{nextStyle}}">›</button>
</div>
<h1 class="h" style="font-weight: 700; font-size: clamp(36px, 4.6vw, 56px); line-height: 1.05; margin-top: 12px">Histórico</h1>""",
    """<span class="stat"><b>{{hTarefas}}</b>{{lTarefas}}</span><span class="stat"><b>{{hEstudo}}</b>de estudo</span><span class="stat"><b>{{hEx}}</b>{{lEx}}</span>""")

HROW = """<li class="row" style="min-height: 56px; flex-wrap: wrap; gap: 6px 14px; padding: 10px 0">
<span style="flex: 1 1 120px; font-weight: 600">{{d.nome}}</span>
<span class="lbl" style="flex: none">{{d.reg}}</span>
<span class="lbl" style="flex: none">{{d.sono}}</span>
<span class="lbl" style="flex: none">{{d.ex}}</span>
<span class="lbl" style="flex: none">{{d.est}}</span>
<span class="lbl" style="flex: none">{{d.tar}}</span>
</li>"""

dias_card = card('Dia a dia', '<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{dias}}" as="d" hint-placeholder-count="7">' + HROW + '</sc-for></ul>')
estudo_card = card('Estudo por dia', BARS.replace('[[list]]', 'bars'))
meds_card = card('Medicamentos', """<sc-if value="{{noMeds}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhum medicamento cadastrado na Saúde.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{meds}}" as="m" hint-placeholder-count="0"><li class="row" style="min-height: 52px; gap: 12px">
<span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{m.label}}</span>
<span style="display: flex; gap: 4px" aria-hidden="true"><sc-for list="{{m.dots}}" as="o" hint-placeholder-count="7"><span style="{{o.style}}"></span></sc-for></span>
<span style="font-weight: 600; min-width: 64px; text-align: right">{{m.n}}</span></li></sc-for></ul>""")
notas_card = card('Notas da semana', """<sc-if value="{{noNotas}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma nota nesta semana.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{notas}}" as="n" hint-placeholder-count="0"><li style="border-top: 1px solid #D2D2D7; padding: 12px 0"><p class="lbl" style="margin: 0">{{n.dia}}</p><p style="margin: 4px 0 0; white-space: pre-line">{{n.txt}}</p></li></sc-for></ul>""")

habs_card = meds_card.replace('Medicamentos', 'Hábitos').replace('{{noMeds}}', '{{noHabs}}').replace('Nenhum medicamento cadastrado na Saúde.', 'Nenhum hábito cadastrado.').replace('{{meds}}', '{{habs}}')
hist_main = '\n'.join([hist_top, two_cols(dias_card + notas_card, estudo_card + habs_card + meds_card, '2 1 460px', '1 1 300px')])

HIST_JS = r"""class Component extends DCLogic {
  constructor(props) { super(props); this.state = { off: 0, v: 0 }; }
""" + BASE_JS + r"""
  renderVals() {
    const s = this.state || {};
    const out = { backup: () => this.backup(), restore: (e) => this.restore(e), conta: window.__rumaviModo === 'demo' ? 'Demonstração' : '', dadosTxt: this.dadosTxt() };
    const days = this.week(this.dayOf(7 * (s.off || 0)));
    const keys = days.map((d) => this.key(d));
    const hoje = this.key(this.dayOf(0));
    out.weekLabel = this.weekLabel(days);
    out.prev = () => this.setState({ off: (s.off || 0) - 1 });
    out.next = () => { if ((s.off || 0) < 0) this.setState({ off: s.off + 1 }); };
    out.nextStyle = 'width: 36px; height: 36px' + ((s.off || 0) >= 0 ? '; opacity: .3; cursor: default' : '');
    const tarefas = this.tasks(), estudos = this.sessions();
    const nomes = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo'];
    let totT = 0, totE = 0, totX = 0;
    const porDia = [];
    out.notas = [];
    out.dias = days.map((d, i) => {
      const k = keys[i];
      const dia = Object.assign({ refeicoes: {}, sono: null, lazer: [], exercicio: false, nota: '' }, this.load('dia:' + k, {}));
      const meals = Object.keys(dia.refeicoes || {}).filter((x) => dia.refeicoes[x]).length;
      const reg = meals + (dia.sono ? 1 : 0) + ((dia.lazer || []).length ? 1 : 0) + (dia.exercicio ? 1 : 0) + (dia.nota && dia.nota.trim() ? 1 : 0);
      const min = estudos.filter((x) => x.date === k).reduce((a, x) => a + (x.min || 0), 0);
      const tar = tarefas.filter((x) => x.done && (x.doneAt || x.date) === k).length;
      totT += tar; totE += min; if (dia.exercicio) totX++;
      porDia.push(min);
      if (dia.nota && dia.nota.trim()) out.notas.push({ dia: nomes[i] + ', ' + d.getDate(), txt: dia.nota.trim() });
      const futuro = k > hoje;
      const nome = nomes[i] + ', ' + d.getDate() + (k === hoje ? ' · hoje' : '');
      if (futuro) return { nome: nome, reg: 'ainda não chegou', sono: '', ex: '', est: '', tar: '' };
      return { nome: nome,
        reg: reg + ' de 8 registros',
        sono: dia.sono ? 'Sono ' + dia.sono.h + 'h' + (dia.sono.m ? String(dia.sono.m).padStart(2, '0') : '') : 'Sono sem registro',
        ex: dia.exercicio ? 'Exercício feito' : 'Sem exercício',
        est: 'Estudo ' + this.fmtMin(min),
        tar: this.plural(tar, '1 tarefa feita', '{n} tarefas feitas', '0 tarefas') };
    });
    out.noNotas = out.notas.length === 0;
    out.hTarefas = String(totT); out.lTarefas = totT === 1 ? 'tarefa concluída' : 'tarefas concluídas';
    out.hEstudo = this.fmtMin(totE);
    out.hEx = String(totX); out.lEx = totX === 1 ? 'dia com exercício' : 'dias com exercício';
    out.bars = this.barsFor(days, porDia, (v) => v ? this.fmtMin(v) : '0');
    const seg = days[0];
    const marks = this.load('meds:' + seg.getFullYear() + '-' + (seg.getMonth() + 1) + '-' + seg.getDate(), {});
    const meds = this.load('medicamentos', []);
    out.noMeds = meds.length === 0;
    const hmarks = this.load('hab:' + seg.getFullYear() + '-' + (seg.getMonth() + 1) + '-' + seg.getDate(), {});
    const habs = this.load('habitos', []);
    out.noHabs = habs.length === 0;
    out.habs = habs.map((m) => { const got = hmarks[m.id] || []; return { label: m.label, n: got.length + ' de 7',
      dots: [0, 1, 2, 3, 4, 5, 6].map((i) => ({ style: 'width: 10px; height: 10px; border-radius: 50%; background: ' + (got.indexOf(i) >= 0 ? '#0A6CFF' : '#D2D2D7') })) }; });
    out.meds = meds.map((m) => {
      const got = marks[m.id] || [];
      return { label: m.label, n: got.length + ' de 7',
        dots: [0, 1, 2, 3, 4, 5, 6].map((i) => ({ style: 'width: 10px; height: 10px; border-radius: 50%; background: ' + (got.indexOf(i) >= 0 ? '#0A6CFF' : '#D2D2D7') })) };
    });
    return out;
  }
}"""

PAGES = [
    ('Painel.dc.html', 'Meu dia', dia_main, DIA_JS, 1700),
    ('Trabalho.dc.html', 'Trabalho', trab_main, TRAB_JS, 1100),
    ('Estudo.dc.html', 'Estudos', est_main, EST_JS, 1250),
    ('Historico.dc.html', 'Histórico', hist_main, HIST_JS, 1100),
]

if __name__ == '__main__':
    for file, title, main, logic, h in PAGES:
        html = page(file, title, main, logic, h)
        from palette_orbita import apply as _pal
        open(os.path.join(OUT, file), 'w', encoding='utf-8').write(_pal(html))
        print(file, len(html))
