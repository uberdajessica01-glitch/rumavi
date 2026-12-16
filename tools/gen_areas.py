"""Gera Hábitos, Finanças, Casa, Método e Rumavi de 7 dias.

Uso: python3 tools/gen_areas.py   (rode depois de tools/gen_app.py e tools/gen_orbita.py)
Tudo começa vazio. Os dados ficam no navegador e, na conta da dona, sincronizam com a nuvem.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_app import CHECK, XICON, OUT  # noqa: E402
from gen_orbita import page, head_row, card, two_cols, BASE_JS, PREV, NEXT  # noqa: E402

PILL = '<span style="display: inline-block; background: #F5F5F7; border-radius: 980px; padding: 8px 16px; font-size: 14px; font-weight: 500">{{weekLabel}}</span>'


def h1(t):
    return f'<h1 class="h" style="font-weight: 700; font-size: clamp(36px, 4.6vw, 56px); line-height: 1.05; margin-top: 12px">{t}</h1>'


def nav_pill(label_hole, prev, nxt, prev_lbl, next_lbl):
    return f'''<div style="display: inline-flex; align-items: center; gap: 4px; background: #F5F5F7; border-radius: 980px; padding: 4px">
<button type="button" class="icon" onClick="{{{{{prev}}}}}" aria-label="{prev_lbl}" style="width: 36px; height: 36px">{PREV}</button>
<span style="font-size: 14px; font-weight: 500; padding: 0 6px">{{{{{label_hole}}}}}</span>
<button type="button" class="icon" onClick="{{{{{nxt}}}}}" aria-label="{next_lbl}" style="{{{{nextStyle}}}}">{NEXT}</button>
</div>'''


INPUT = 'min-height: 46px; padding: 0 16px; border-radius: 12px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F; box-sizing: border-box; width: 100%'

# grade de segunda a domingo, a mesma dos medicamentos
DAYCELLS = '''<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; margin-top: 8px">
<sc-for list="{{m.days}}" as="d" hint-placeholder-count="7"><button type="button" onClick="{{d.toggle}}" aria-pressed="{{d.pressed}}" aria-label="{{d.aria}}" style="{{d.style}}"><span style="font-size: 12px; font-weight: 600">{{d.wd}}</span><span style="{{d.mark}}">[[check]]</span></button></sc-for>
</div>'''.replace('[[check]]', CHECK)

AREA_JS = r'''
  mk(d) { return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  brl(v) { return (Number(v) || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }); }
  num(s) { s = String(s == null ? '' : s).trim().replace(/[R$\s]/g, ''); if (s.indexOf(',') >= 0 || /^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '').replace(',', '.'); const n = parseFloat(s); return isFinite(n) ? Math.round(n * 100) / 100 : 0; }
  uid() { return String(Date.now()) + Math.random().toString(36).slice(2, 6); }
  cell(label, i, idx, on, enabled, toggle) {
    const wds = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'];
    const fut = i > idx, today = i === idx, off = fut || !enabled;
    return {
      wd: wds[i], pressed: on ? 'true' : 'false',
      aria: label + ', ' + wds[i] + (on ? ', feito' : (enabled ? ', não feito' : ', não se aplica')),
      style: 'min-height: 58px; padding: 6px 0; border-radius: 12px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; font: inherit; cursor: ' + (off ? 'default' : 'pointer') + '; ' +
        (on ? 'background: #0A6CFF; color: #FFFFFF; border: 1px solid #0A6CFF; box-shadow: 0 0 10px rgba(10,108,255,.45)'
            : (enabled ? 'background: #FFFFFF; color: ' + (today ? '#0A6CFF' : '#6E6E73') + '; border: ' + (today ? '2px solid #0A6CFF' : '1px solid #D2D2D7')
                       : 'background: transparent; color: #A1A1A6; border: 1px dashed #D2D2D7')) +
        (fut && enabled ? '; opacity: .4' : ''),
      mark: 'display: grid; place-items: center; height: 16px; visibility: ' + (on ? 'visible' : 'hidden'),
      toggle: () => { if (!off) toggle(); }
    };
  }
  markToggle(key, id, i) {
    const all = this.load(key, {});
    const cur = all[id] || [];
    all[id] = cur.indexOf(i) >= 0 ? cur.filter((x) => x !== i) : cur.concat([i]);
    this.save(key, all);
    this.bump();
  }
  streak(prefix, id) {
    const cache = {};
    const marked = (x) => { const w = this.week(x); const k = prefix + this.mk(w[0]); if (!(k in cache)) cache[k] = this.load(k, {}); return (cache[k][id] || []).indexOf((x.getDay() + 6) % 7) >= 0; };
    const x = this.dayOf(0);
    if (!marked(x)) x.setDate(x.getDate() - 1);
    let n = 0;
    while (n < 400 && marked(x)) { n++; x.setDate(x.getDate() - 1); }
    return n;
  }
  baseOut() { return { backup: () => this.backup(), restore: (e) => this.restore(e), conta: window.__rumaviModo === 'demo' ? 'Demonstração' : '', dadosTxt: this.dadosTxt() }; }
'''


def logic(constructor, body):
    return 'class Component extends DCLogic {\n  constructor(props) { super(props); this.state = ' + constructor + '; }\n' + BASE_JS + AREA_JS + '  renderVals() {\n    const s = this.state || {};\n    const out = this.baseOut();\n' + body + '\n    return out;\n  }\n}'


# ======================= HÁBITOS =======================
hab_top = head_row(PILL + h1('Hábitos'),
                   '<span class="stat"><b>{{hHoje}}</b>feitos hoje</span><span class="stat"><b>{{hMelhor}}</b>{{lMelhor}}</span>')
hab_add = '''<form class="card" onSubmit="{{addHab}}" style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 14px; border-radius: 24px">
<label class="sr" for="add-hab">Novo hábito</label>
<input id="add-hab" name="q" autocomplete="off" placeholder="Ex.: ler 10 páginas" style="flex: 1 1 240px; min-width: 0; min-height: 48px; padding: 0 18px; border-radius: 14px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F">
<label class="sr" for="hora-hab">Horário do lembrete (opcional)</label>
<input id="hora-hab" name="hora" type="time" title="Horário do lembrete (opcional)" style="flex: 0 0 130px; min-height: 48px; padding: 0 12px; border-radius: 14px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F">
<button type="submit" class="pill">Adicionar</button>
</form>'''
hab_list = card('Esta semana', ('''<sc-if value="{{noHab}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhum hábito ainda. Comece por um só, pequeno o bastante para caber num dia ruim.</p></sc-if>
<sc-for list="{{habs}}" as="m" hint-placeholder-count="0">
<div style="border-top: 1px solid #D2D2D7; padding: 12px 0 14px; margin-top: 10px">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; justify-content: space-between"><span style="flex: 1 1 140px; font-weight: 600; font-size: 16px; overflow-wrap: anywhere">{{m.label}}</span>
<span style="display: flex; align-items: center; gap: 6px"><sc-if value="{{m.temHora}}" hint-placeholder-val="{{false}}"><span class="lbl" style="white-space: nowrap">{{m.hora}}</span></sc-if><span class="badge" style="white-space: nowrap">{{m.streak}}</span><span class="lbl" style="white-space: nowrap">{{m.count}}</span><button type="button" class="x" onClick="{{m.remove}}" aria-label="Remover {{m.label}}">[[x]]</button></span></div>
''' + DAYCELLS + '''
</div>
</sc-for>''').replace('[[x]]', XICON))
hab_side = card('Como eu conto', '''<p class="empty" style="margin-top: 10px">Eu conto a semana, não o dia. Se um dia falhar, tudo bem.</p>
<p class="empty">Quatro hábitos já é bastante. Antes de criar outro, vale pausar um.</p>
<p class="empty">A sequência mostra quantos dias seguidos você marcou até hoje.</p>
<p class="empty">Com horário, eu aviso no celular. Os lembretes se ligam em <a href="/conta">Minha conta</a>.</p>''')
hab_main = '\n'.join([hab_top, hab_add, two_cols(hab_list, hab_side, '2 1 460px', '1 1 280px')])
HAB_JS = logic('{ v: 0 }', r'''
    const days = this.week(this.dayOf(0));
    const idx = (this.dayOf(0).getDay() + 6) % 7;
    out.weekLabel = this.weekLabel(days);
    const wk = 'hab:' + this.mk(days[0]);
    const marks = this.load(wk, {});
    const habs = this.load('habitos', []);
    out.noHab = habs.length === 0;
    let melhor = 0;
    out.habs = habs.map((h) => {
      const got = marks[h.id] || [];
      const st = this.streak('hab:', h.id);
      melhor = Math.max(melhor, st);
      return { label: h.label, hora: h.hora || '', temHora: !!h.hora, count: got.length + (got.length === 1 ? ' dia' : ' dias'),
        streak: st ? st + (st === 1 ? ' dia seguido' : ' dias seguidos') : 'começa hoje',
        remove: () => { this.save('habitos', this.load('habitos', []).filter((x) => x.id !== h.id)); this.bump(); },
        days: [0, 1, 2, 3, 4, 5, 6].map((i) => this.cell(h.label, i, idx, got.indexOf(i) >= 0, true, () => this.markToggle(wk, h.id, i))) };
    });
    out.hHoje = habs.filter((h) => (marks[h.id] || []).indexOf(idx) >= 0).length + ' de ' + habs.length;
    out.hMelhor = String(melhor); out.lMelhor = melhor === 1 ? 'dia seguido, o melhor' : 'dias seguidos, o melhor';
    out.addHab = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (!v) return; f.elements.q.value = ''; const it = { id: this.uid(), label: v }; if (/^\d{2}:\d{2}$/.test(f.elements.hora.value)) { it.hora = f.elements.hora.value; f.elements.hora.value = ''; } this.save('habitos', this.load('habitos', []).concat([it])); this.bump(); };''')


# ======================= FINANÇAS =======================
fin_top = head_row(nav_pill('mesLabel', 'prevM', 'nextM', 'Mês anterior', 'Mês seguinte') + h1('Finanças'),
                   '<span class="stat"><b>{{fEntrou}}</b>entrou</span><span class="stat"><b>{{fSaiu}}</b>saiu</span><span class="stat"><b>{{fSobrou}}</b>{{lSobrou}}</span>')
fin_alerta = '''<sc-if value="{{temAlerta}}" hint-placeholder-val="{{false}}"><section class="card" style="border: 2px solid #0A6CFF">
<h2 class="h" style="font-weight: 700; font-size: 19px">Vence em breve</h2>
<ul style="list-style: none; margin: 8px 0 0; padding: 0"><sc-for list="{{alertas}}" as="a" hint-placeholder-count="0"><li class="row" style="min-height: 46px; gap: 12px"><span style="flex: 1; min-width: 0">{{a.nome}}</span><span class="badge" style="{{a.bstyle}}">{{a.quando}}</span><span style="font-weight: 600">{{a.valor}}</span></li></sc-for></ul>
</section></sc-if>'''

ROWFORM = '''<form class="add" onSubmit="{{[[h]]}}" style="flex-wrap: wrap">
[[fields]]
<button type="submit" class="pill">Adicionar</button>
</form>'''


def field(name, label, ph, mode='text', grow='2 1 160px'):
    im = {'num': ' inputmode="decimal"', 'dia': ' inputmode="numeric"'}.get(mode, '')
    return f'<div style="flex: {grow}; min-width: 0"><label class="sr" for="f-{name}">{label}</label><input id="f-{name}" name="{name}" autocomplete="off" placeholder="{ph}"{im} style="{INPUT}"></div>'


contas_card = card('Contas fixas', ROWFORM.replace('[[h]]', 'addConta').replace('[[fields]]',
    field('cnome', 'Nome da conta', 'Ex.: internet') + field('cvalor', 'Valor', 'R$ 0,00', 'num', '1 1 100px') + field('cdia', 'Dia do vencimento', 'Dia', 'dia', '0 1 74px')) + '''
<sc-if value="{{noContas}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma conta fixa. Cadastre uma vez e eu repito todo mês.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{contas}}" as="t" hint-placeholder-count="0"><li class="row" style="gap: 10px">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}" aria-label="Marcar {{t.nome}} como paga">
<sc-if value="{{t.paga}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span></sc-if><sc-if value="{{t.aberta}}" hint-placeholder-val="{{true}}"><span class="dot"></span></sc-if>
<span style="display: flex; flex-direction: column; min-width: 0"><span class="{{t.cls}}">{{t.nome}}</span><span class="lbl" style="font-weight: 500">{{t.vence}}</span></span>
</button>
<span class="badge" style="{{t.bstyle}}">{{t.status}}</span><span style="font-weight: 600; white-space: nowrap">{{t.valor}}</span>
<button type="button" class="x" onClick="{{t.remove}}" aria-label="Remover {{t.nome}}">[[x]]</button></li></sc-for></ul>
<p class="lbl" style="margin: 12px 0 0">{{contasRes}}</p>'''.replace('[[check]]', CHECK).replace('[[x]]', XICON))


def money_list(title, hole, h, nome_ph, empty, total):
    return card(title, ROWFORM.replace('[[h]]', h).replace('[[fields]]',
        field(hole + 'd', 'Descrição', nome_ph) + field(hole + 'v', 'Valor', 'R$ 0,00', 'num', '1 1 110px')) + f'''
<sc-if value="{{{{no_{hole}}}}}" hint-placeholder-val="{{{{true}}}}"><p class="empty">{empty}</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{{{{hole}}}}}" as="t" hint-placeholder-count="0"><li class="row" style="min-height: 50px; gap: 10px">
<span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{{{t.desc}}}}</span><span class="lbl">{{{{t.dia}}}}</span><span style="font-weight: 600; white-space: nowrap">{{{{t.valor}}}}</span>
<button type="button" class="x" onClick="{{{{t.remove}}}}" aria-label="Remover {{{{t.desc}}}}">{XICON}</button></li></sc-for></ul>
<p class="lbl" style="margin: 12px 0 0">{total}</p>''')


gastos_card = money_list('Gastos do mês', 'gastos', 'addGasto', 'Ex.: mercado', 'Nenhum gasto anotado neste mês.', 'Total {{gastosTot}}')
entradas_card = money_list('Entradas do mês', 'entradas', 'addEntrada', 'Ex.: salário', 'Nada anotado como entrada neste mês.', 'Total {{entradasTot}}')
metas_card = card('Metas', ROWFORM.replace('[[h]]', 'addMeta').replace('[[fields]]',
    field('mnome', 'Nome da meta', 'Ex.: reserva de emergência') + field('malvo', 'Valor da meta', 'R$ 0,00', 'num', '1 1 110px')) + '''
<sc-if value="{{noMetas}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma meta. Uma meta com valor anda mais do que três soltas.</p></sc-if>
<sc-for list="{{metas}}" as="m" hint-placeholder-count="0"><div style="border-top: 1px solid #D2D2D7; padding: 12px 0; margin-top: 10px">
<div style="display: flex; align-items: center; gap: 8px; justify-content: space-between"><span style="font-weight: 600; overflow-wrap: anywhere">{{m.nome}}</span><span style="display: flex; align-items: center; gap: 4px"><span class="lbl">{{m.txt}}</span><button type="button" class="x" onClick="{{m.remove}}" aria-label="Remover {{m.nome}}">[[x]]</button></span></div>
<div class="track" style="margin-top: 8px"><div class="fill" style="{{m.fill}}"></div></div>
<form onSubmit="{{m.guardar}}" style="display: flex; gap: 8px; margin-top: 10px"><label class="sr" for="g-{{m.id}}">Quanto guardar em {{m.nome}}</label><input id="g-{{m.id}}" name="g" inputmode="decimal" autocomplete="off" placeholder="R$ 0,00" style="[[input]]; flex: 1"><button type="submit" class="ghost">Guardar</button></form>
</div></sc-for>'''.replace('[[x]]', XICON).replace('[[input]]', INPUT))
fin_main = '\n'.join([fin_top, fin_alerta, two_cols(contas_card + gastos_card, entradas_card + metas_card, '3 1 460px', '2 1 320px')])
FIN_JS = logic('{ v: 0, mOff: 0 }', r'''
    const hoje = this.dayOf(0);
    const base = new Date(hoje.getFullYear(), hoje.getMonth() + (s.mOff || 0), 1, 12);
    const ym = base.getFullYear() + '-' + String(base.getMonth() + 1).padStart(2, '0');
    const atual = (s.mOff || 0) === 0;
    const ml = base.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' });
    out.mesLabel = this.cap(ml);
    out.prevM = () => this.setState({ mOff: (s.mOff || 0) - 1 });
    out.nextM = () => { if ((s.mOff || 0) < 0) this.setState({ mOff: s.mOff + 1 }); };
    out.nextStyle = 'width: 36px; height: 36px' + (atual ? '; opacity: .3; cursor: default' : '');
    // contas fixas (as antigas da lista viram contas sem valor)
    let contas = this.load('fin:contas', null);
    if (!contas) { contas = this.load('contas', []).map((c) => ({ id: c.id || this.uid(), nome: c.label, valor: 0, dia: null })); this.save('fin:contas', contas); }
    const pk = 'fin:pagas:' + ym;
    const pagas = this.load(pk, []);
    const ultimo = new Date(base.getFullYear(), base.getMonth() + 1, 0).getDate();
    const hd = hoje.getDate();
    const ord = contas.slice().sort((a, b) => (a.dia || 99) - (b.dia || 99));
    const info = (c) => {
      const paga = pagas.indexOf(c.id) >= 0;
      const dia = c.dia ? Math.min(c.dia, ultimo) : null;
      let status = paga ? 'Paga' : 'A pagar', tom = paga ? 'ok' : 'neutro', falta = null;
      if (!paga && dia && atual) { falta = dia - hd; status = falta < 0 ? 'Atrasada' : (falta === 0 ? 'Vence hoje' : (falta === 1 ? 'Vence amanhã' : 'Vence em ' + falta + ' dias')); tom = falta < 0 ? 'alerta' : (falta <= 3 ? 'perto' : 'neutro'); }
      if (!paga && dia && (s.mOff || 0) < 0) { status = 'Não marcada'; tom = 'neutro'; }
      const bstyle = tom === 'alerta' ? 'color: #B0402B; background: rgba(240,140,120,.2)' : (tom === 'ok' ? 'color: #2C8660; background: rgba(140,214,178,.35)' : (tom === 'perto' ? '' : 'color: #6E6E73; background: #E8E8ED'));
      return { paga: paga, dia: dia, status: status, falta: falta, bstyle: bstyle };
    };
    out.contas = ord.map((c) => {
      const i = info(c);
      return { nome: c.nome, valor: c.valor ? this.brl(c.valor) : 'sem valor', vence: i.dia ? 'vence dia ' + i.dia : 'sem dia definido',
        paga: i.paga, aberta: !i.paga, pressed: i.paga ? 'true' : 'false', cls: i.paga ? 'lab done' : 'lab', status: i.status, bstyle: i.bstyle,
        toggle: () => { const p = this.load(pk, []); this.save(pk, p.indexOf(c.id) >= 0 ? p.filter((x) => x !== c.id) : p.concat([c.id])); this.bump(); },
        remove: () => { this.save('fin:contas', this.load('fin:contas', []).filter((x) => x.id !== c.id)); this.bump(); } };
    });
    out.noContas = contas.length === 0;
    const totC = contas.reduce((a, c) => a + (c.valor || 0), 0);
    const pagoC = contas.filter((c) => pagas.indexOf(c.id) >= 0).reduce((a, c) => a + (c.valor || 0), 0);
    out.contasRes = contas.length ? 'Total ' + this.brl(totC) + ' · pago ' + this.brl(pagoC) + ' · falta ' + this.brl(totC - pagoC) : '';
    out.addConta = (e) => {
      const f = this.form(e); const nome = String(f.elements.cnome.value || '').trim(); if (!nome) return;
      const dia = parseInt(f.elements.cdia.value, 10);
      const c = { id: this.uid(), nome: nome, valor: this.num(f.elements.cvalor.value), dia: dia >= 1 && dia <= 31 ? dia : null };
      f.elements.cnome.value = ''; f.elements.cvalor.value = ''; f.elements.cdia.value = '';
      this.save('fin:contas', this.load('fin:contas', []).concat([c])); this.bump();
    };
    // alertas: só no mês atual, contas a pagar nos próximos 5 dias ou atrasadas
    out.alertas = atual ? ord.map((c) => Object.assign({ c: c }, info(c))).filter((i) => !i.paga && i.falta !== null && i.falta <= 5)
      .map((i) => ({ nome: i.c.nome, quando: i.status, valor: i.c.valor ? this.brl(i.c.valor) : '', bstyle: i.bstyle })) : [];
    out.temAlerta = out.alertas.length > 0;
    // gastos e entradas do mês
    const mlist = (nome, h, ph) => {
      const k = 'fin:' + nome + ':' + ym;
      const items = this.load(k, []);
      out[nome] = items.slice().reverse().map((t) => ({ desc: t.desc, dia: t.dia ? 'dia ' + t.dia : '', valor: this.brl(t.valor),
        remove: () => { this.save(k, this.load(k, []).filter((x) => x.id !== t.id)); this.bump(); } }));
      out['no_' + nome] = items.length === 0;
      const tot = items.reduce((a, t) => a + (t.valor || 0), 0);
      out[nome + 'Tot'] = this.brl(tot);
      out[h] = (e) => {
        const f = this.form(e); const d = String(f.elements[nome + 'd'].value || '').trim(); const v = this.num(f.elements[nome + 'v'].value);
        if (!d || !v) return;
        f.elements[nome + 'd'].value = ''; f.elements[nome + 'v'].value = '';
        this.save(k, this.load(k, []).concat([{ id: this.uid(), desc: d, valor: v, dia: atual ? hd : null }])); this.bump();
      };
      return tot;
    };
    const gastos = mlist('gastos', 'addGasto');
    const entradas = mlist('entradas', 'addEntrada');
    const saiu = pagoC + gastos;
    out.fEntrou = this.brl(entradas); out.fSaiu = this.brl(saiu);
    out.fSobrou = this.brl(entradas - saiu); out.lSobrou = entradas - saiu < 0 ? 'faltou' : 'sobrou';
    // metas
    const metas = this.load('fin:metas', []);
    out.noMetas = metas.length === 0;
    out.metas = metas.map((m) => {
      const pct = m.alvo ? Math.min(100, Math.round((m.guardado || 0) / m.alvo * 100)) : 0;
      return { id: m.id, nome: m.nome, txt: this.brl(m.guardado || 0) + ' de ' + this.brl(m.alvo) + ' · ' + pct + '%', fill: 'width: ' + pct + '%',
        remove: () => { this.save('fin:metas', this.load('fin:metas', []).filter((x) => x.id !== m.id)); this.bump(); },
        guardar: (e) => { const f = this.form(e); const v = this.num(f.elements.g.value); if (!v) return; f.elements.g.value = '';
          this.save('fin:metas', this.load('fin:metas', []).map((x) => x.id === m.id ? Object.assign({}, x, { guardado: Math.round(((x.guardado || 0) + v) * 100) / 100 }) : x)); this.bump(); } };
    });
    out.addMeta = (e) => { const f = this.form(e); const nome = String(f.elements.mnome.value || '').trim(); const alvo = this.num(f.elements.malvo.value); if (!nome || !alvo) return;
      f.elements.mnome.value = ''; f.elements.malvo.value = ''; this.save('fin:metas', this.load('fin:metas', []).concat([{ id: this.uid(), nome: nome, alvo: alvo, guardado: 0 }])); this.bump(); };''')


# ======================= CASA =======================
casa_top = head_row(PILL + h1('Casa'), '<span class="stat"><b>{{cHoje}}</b>{{lHoje}}</span><span class="stat"><b>{{cCompras}}</b>na lista de compras</span>')
casa_add = '''<form class="card" onSubmit="{{addRotina}}" style="display: flex; flex-direction: column; gap: 12px; padding: 16px; border-radius: 24px">
<div style="display: flex; flex-wrap: wrap; gap: 10px">
<label class="sr" for="add-rot">Nova tarefa da casa</label>
<input id="add-rot" name="q" autocomplete="off" placeholder="Ex.: tirar o lixo" style="flex: 1 1 240px; min-width: 0; min-height: 48px; padding: 0 18px; border-radius: 14px; border: 1px solid #D2D2D7; background: #FFFFFF; font: inherit; color: #1D1D1F">
<button type="submit" class="pill">Adicionar</button>
</div>
<div role="group" aria-label="Em quais dias" style="display: flex; flex-wrap: wrap; gap: 6px; align-items: center"><span class="lbl" style="margin-right: 4px">Em quais dias</span>
<sc-for list="{{diasSel}}" as="d" hint-placeholder-count="7"><button type="button" class="{{d.cls}}" onClick="{{d.pick}}" aria-pressed="{{d.sel}}" style="min-height: 36px; padding: 0 12px; font-size: 14px">{{d.label}}</button></sc-for></div>
</form>'''
casa_hoje = card('Hoje', '''<sc-if value="{{noHoje}}" hint-placeholder-val="{{true}}"><p class="empty">{{vazioHoje}}</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{hojeL}}" as="t" hint-placeholder-count="0"><li class="row">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}">
<sc-if value="{{t.done}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span><span class="lab done">{{t.label}}</span></sc-if>
<sc-if value="{{t.open}}" hint-placeholder-val="{{true}}"><span class="dot"></span><span class="lab">{{t.label}}</span></sc-if>
</button></li></sc-for></ul>'''.replace('[[check]]', CHECK))
casa_semana = card('Rotina da semana', ('''<sc-if value="{{noRot}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma tarefa fixa. Cadastre e escolha os dias, que eu mostro cada uma no dia certo.</p></sc-if>
<sc-for list="{{rot}}" as="m" hint-placeholder-count="0">
<div style="border-top: 1px solid #D2D2D7; padding: 12px 0 14px; margin-top: 10px">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; justify-content: space-between"><span style="flex: 1 1 140px; font-weight: 600; font-size: 16px; overflow-wrap: anywhere">{{m.label}}</span>
<span style="display: flex; align-items: center; gap: 6px"><span class="lbl" style="white-space: nowrap">{{m.count}}</span><button type="button" class="x" onClick="{{m.remove}}" aria-label="Remover {{m.label}}">[[x]]</button></span></div>
''' + DAYCELLS + '''
</div></sc-for>''').replace('[[x]]', XICON))


def simple_list(title, hole, h, ph, empty, extra=''):
    return card(title, f'''<form class="add" onSubmit="{{{{{h}}}}}"><label class="sr" for="add-{hole}">{title}: novo item</label><input id="add-{hole}" name="q" autocomplete="off" placeholder="{ph}"><button type="submit" class="pill">Adicionar</button></form>
<sc-if value="{{{{no_{hole}}}}}" hint-placeholder-val="{{{{true}}}}"><p class="empty">{empty}</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{{{{hole}}}}}" as="t" hint-placeholder-count="0"><li class="row">
<button type="button" class="chk" onClick="{{{{t.toggle}}}}" aria-pressed="{{{{t.pressed}}}}">
<sc-if value="{{{{t.done}}}}" hint-placeholder-val="{{{{false}}}}"><span class="dot on">{CHECK}</span><span class="lab done">{{{{t.label}}}}</span></sc-if>
<sc-if value="{{{{t.open}}}}" hint-placeholder-val="{{{{true}}}}"><span class="dot"></span><span class="lab">{{{{t.label}}}}</span></sc-if>
</button><button type="button" class="x" onClick="{{{{t.remove}}}}" aria-label="Remover {{{{t.label}}}}">{XICON}</button></li></sc-for></ul>{extra}''')


compras_card = simple_list('Lista de compras', 'compras', 'addCompras', 'Ex.: café', 'Lista vazia.',
                           '<sc-if value="{{temComprados}}" hint-placeholder-val="{{false}}"><button type="button" class="ghost" onClick="{{limparCompras}}" style="margin-top: 12px; font-size: 14px">Tirar os comprados</button></sc-if>')
manut_card = simple_list('O que precisa de conserto', 'manutencao', 'addManutencao', 'Ex.: torneira da cozinha', 'Nada para consertar.')
casa_main = '\n'.join([casa_top, casa_add, two_cols(casa_hoje + casa_semana, compras_card + manut_card, '3 1 440px', '2 1 300px')])

LISTS_JS = r'''
    const lst = (k, h) => {
      const items = this.load(k, []);
      out[k] = items.map((t) => ({ label: t.label, done: !!t.done, open: !t.done, pressed: t.done ? 'true' : 'false',
        toggle: () => { this.save(k, this.load(k, []).map((x) => x.id === t.id ? Object.assign({}, x, { done: !x.done }) : x)); this.bump(); },
        remove: () => { this.save(k, this.load(k, []).filter((x) => x.id !== t.id)); this.bump(); } }));
      out['no_' + k] = items.length === 0;
      out[h] = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (!v) return; f.elements.q.value = ''; this.save(k, this.load(k, []).concat([{ id: this.uid(), label: v, done: false }])); this.bump(); };
      return items;
    };'''
CASA_JS = logic('{ v: 0, dias: [] }', LISTS_JS + r'''
    const days = this.week(this.dayOf(0));
    const idx = (this.dayOf(0).getDay() + 6) % 7;
    out.weekLabel = this.weekLabel(days);
    const nomes = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'];
    const sel = s.dias || [];
    out.diasSel = nomes.map((n, i) => ({ label: n, sel: sel.indexOf(i) >= 0 ? 'true' : 'false', cls: sel.indexOf(i) >= 0 ? 'chip on' : 'chip',
      pick: () => this.setState({ dias: sel.indexOf(i) >= 0 ? sel.filter((x) => x !== i) : sel.concat([i]).sort() }) }));
    // tarefas antigas da lista "rotina" viram tarefas de todo dia
    let rot = this.load('casa:rotina', null);
    if (!rot) { rot = this.load('rotina', []).map((t) => ({ id: t.id || this.uid(), label: t.label, dias: [0, 1, 2, 3, 4, 5, 6] })); this.save('casa:rotina', rot); }
    const wk = 'casa:' + this.mk(days[0]);
    const marks = this.load(wk, {});
    out.addRotina = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (!v) return; f.elements.q.value = '';
      const ds = sel.length ? sel : [idx];
      this.save('casa:rotina', this.load('casa:rotina', []).concat([{ id: this.uid(), label: v, dias: ds }])); this.setState({ dias: [], v: (s.v || 0) + 1 }); };
    out.noRot = rot.length === 0;
    out.rot = rot.map((t) => {
      const got = marks[t.id] || [];
      return { label: t.label, count: t.dias.length === 7 ? 'todo dia' : t.dias.map((i) => nomes[i]).join(', '),
        remove: () => { this.save('casa:rotina', this.load('casa:rotina', []).filter((x) => x.id !== t.id)); this.bump(); },
        days: [0, 1, 2, 3, 4, 5, 6].map((i) => this.cell(t.label, i, idx, got.indexOf(i) >= 0, t.dias.indexOf(i) >= 0, () => this.markToggle(wk, t.id, i))) };
    });
    const deHoje = rot.filter((t) => t.dias.indexOf(idx) >= 0);
    out.hojeL = deHoje.map((t) => { const on = (marks[t.id] || []).indexOf(idx) >= 0; return { label: t.label, done: on, open: !on, pressed: on ? 'true' : 'false', toggle: () => this.markToggle(wk, t.id, idx) }; });
    out.noHoje = deHoje.length === 0;
    out.vazioHoje = rot.length ? 'Nada da rotina para hoje.' : 'Sua rotina aparece aqui, dia por dia.';
    const pend = deHoje.filter((t) => (marks[t.id] || []).indexOf(idx) < 0).length;
    out.cHoje = String(pend); out.lHoje = pend === 1 ? 'tarefa pendente hoje' : 'tarefas pendentes hoje';
    const compras = lst('compras', 'addCompras');
    lst('manutencao', 'addManutencao');
    out.cCompras = String(compras.filter((t) => !t.done).length);
    out.temComprados = compras.some((t) => t.done);
    out.limparCompras = () => { this.save('compras', this.load('compras', []).filter((t) => !t.done)); this.bump(); };''')


# ======================= RUMAVI DE 7 DIAS =======================
DIAS = [
    ('Onde o seu tempo vai', 'Eu começo olhando a sua vida como ela está. Sem meta ainda. Só retrato.'),
    ('Seu melhor horário', 'Todo mundo rende mais em alguma parte do dia. Eu quero saber qual é a sua.'),
    ('Três coisas da semana', 'Três já é bastante. O resto pode esperar a próxima semana.'),
    ('Dinheiro sem susto', 'Uma conta esquecida pesa mais do que dez lembradas. Vamos começar por ela.'),
    ('Um hábito pequeno', 'Pequeno de verdade. Algo que caiba em dois minutos, mesmo num dia ruim.'),
    ('A casa em dia', 'Uma tarefa fixa, num dia fixo. A casa agradece e a cabeça também.'),
    ('O que fica', 'Hoje eu fecho a semana com você e monto o seu plano.'),
]
AREAS7 = ['Trabalho', 'Finanças', 'Estudo', 'Saúde', 'Casa', 'Hábitos']


def chips(hole):
    return f'<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px"><sc-for list="{{{{{hole}}}}}" as="c" hint-placeholder-count="3"><button type="button" class="{{{{c.cls}}}}" onClick="{{{{c.pick}}}}" aria-pressed="{{{{c.sel}}}}">{{{{c.label}}}}</button></sc-for></div>'


def q(label, inner):
    return f'<div style="margin-top: 18px"><p style="margin: 0; font-weight: 600">{label}</p>{inner}</div>'


def inp(name, ph, mode=''):
    im = {'num': ' inputmode="decimal"', 'dia': ' inputmode="numeric"'}.get(mode, '')
    return f'<input name="{name}" autocomplete="off" placeholder="{ph}"{im} style="{INPUT}; margin-top: 8px">'


def ta(name, ph):
    return f'<textarea name="{name}" rows="3" placeholder="{ph}" style="font: inherit; width: 100%; box-sizing: border-box; margin-top: 8px; padding: 12px 16px; border: 1px solid #D2D2D7; border-radius: 12px; background: #FFFFFF; color: #1D1D1F; resize: vertical"></textarea>'


PERGUNTAS = {
    1: q('Quais áreas pesam mais agora?', chips('areas')) + q('Numa frase, como está a sua semana?', ta('frase', 'Ex.: corrida, com pouco tempo para mim.')),
    2: q('Em que parte do dia você rende mais?', chips('horas')) + q('Quanto tempo de foco cabe num dia comum?', chips('focos')),
    3: q('Quais são as três coisas desta semana?', inp('p1', 'Primeira') + inp('p2', 'Segunda') + inp('p3', 'Terceira'))
       + '<p class="lbl" style="margin: 10px 0 0; font-weight: 500">Eu coloco as três no seu Trabalho, para esta semana.</p>',
    4: q('Qual conta você mais esquece?', inp('conta', 'Ex.: cartão de crédito')) + q('Em que dia ela vence?', inp('dia', 'Dia do mês', 'dia'))
       + q('Quanto costuma ser? Se não souber, pode deixar em branco.', inp('valor', 'R$ 0,00', 'num'))
       + '<p class="lbl" style="margin: 10px 0 0; font-weight: 500">Eu cadastro essa conta nas suas Finanças e aviso quando estiver perto.</p>',
    5: q('Qual hábito cabe em dois minutos?', inp('habito', 'Ex.: beber um copo de água ao acordar'))
       + '<p class="lbl" style="margin: 10px 0 0; font-weight: 500">Eu coloco esse hábito nos seus Hábitos, para marcar dia a dia.</p>',
    6: q('Qual tarefa da casa você quer deixar fixa?', inp('casa', 'Ex.: lavar a roupa')) + q('Em que dia da semana?', chips('diasCasa'))
       + '<p class="lbl" style="margin: 10px 0 0; font-weight: 500">Eu coloco essa tarefa na rotina da Casa.</p>',
    7: q('O que funcionou nesta semana?', ta('funcionou', 'Ex.: as três prioridades. Ficou mais leve.')) + q('O que você quer manter daqui para frente?', ta('manter', 'Ex.: o bloco de foco de manhã.')),
}

dias_html = ''
for n, (titulo, intro) in enumerate(DIAS, 1):
    dias_html += f'''<sc-if value="{{{{ver{n}}}}}" hint-placeholder-val="{{{{{'true' if n == 1 else 'false'}}}}}"><form class="card" onSubmit="{{{{concluir{n}}}}}">
<p class="lbl" style="margin: 0">Dia {n} de 7</p>
<h2 class="h" style="font-weight: 700; font-size: 28px; margin-top: 6px">{titulo}</h2>
<p style="margin: 8px 0 0; color: #6E6E73">{intro}</p>
{PERGUNTAS[n]}
<p class="lbl" style="margin: 14px 0 0; color: #B0402B">{{{{erro}}}}</p>
<button type="submit" class="pill" style="margin-top: 14px">Concluir o dia {n}</button>
</form></sc-if>
'''

sete_top = head_row('<span style="display: inline-block; background: #F5F5F7; border-radius: 980px; padding: 8px 16px; font-size: 14px; font-weight: 500">{{sub}}</span>' + h1('Rumavi de 7 dias'), '')
sete_prog = '''<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px" aria-label="{{progAria}}"><sc-for list="{{prog}}" as="p" hint-placeholder-count="7"><span style="{{p.style}}"></span></sc-for></div>'''
sete_espera = '''<sc-if value="{{espera}}" hint-placeholder-val="{{false}}"><section class="card"><h2 class="h" style="font-weight: 700; font-size: 24px">{{esperaTit}}</h2><p class="empty">{{esperaTxt}}</p></section></sc-if>'''
sete_plano = '''<sc-if value="{{pronto}}" hint-placeholder-val="{{false}}"><section class="card" style="border: 2px solid #0A6CFF">
<p class="lbl" style="margin: 0">Seu plano</p>
<h2 class="h" style="font-weight: 700; font-size: 28px; margin-top: 6px">Pronto. Este é o seu rumo.</h2>
<ul style="list-style: none; margin: 14px 0 0; padding: 0"><sc-for list="{{plano}}" as="p" hint-placeholder-count="0"><li class="row" style="min-height: 52px; gap: 14px; align-items: baseline; padding: 10px 0"><span class="lbl" style="flex: none; width: 130px">{{p.k}}</span><span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{p.v}}</span></li></sc-for></ul>
<div style="display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px"><a class="pill" href="Painel.dc.html">Ir para o Meu dia</a><a class="ghost" href="Metodo.dc.html" style="display: inline-flex; align-items: center; text-decoration: none">Ver no Método</a></div>
</section></sc-if>'''
sete_feitos = '''<sc-if value="{{temFeitos}}" hint-placeholder-val="{{false}}"><section class="card"><h2 class="h" style="font-weight: 700; font-size: 21px">Dias feitos</h2>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{feitos}}" as="f" hint-placeholder-count="0"><li class="row" style="min-height: 50px; gap: 12px"><span class="dot on">[[check]]</span><span style="flex: 1; min-width: 0">{{f.t}}</span><span class="lbl">{{f.d}}</span></li></sc-for></ul>
<sc-if value="{{podeRecomecar}}" hint-placeholder-val="{{false}}"><button type="button" class="ghost" onClick="{{recomecar}}" style="margin-top: 14px; font-size: 14px">Recomeçar os 7 dias</button></sc-if>
</section></sc-if>'''.replace('[[check]]', CHECK)
sete_main = '\n'.join([sete_top, sete_prog, '<div style="max-width: 760px; display: flex; flex-direction: column; gap: 20px">', sete_plano, dias_html, sete_espera, sete_feitos, '</div>'])

SETE_JS = logic('{ v: 0, sel: {}, erro: \'\' }', r'''
    const TIT = __TIT__;
    const AREAS = __AREAS__;
    const demo = window.__rumaviModo === 'demo';
    const hoje = this.key(this.dayOf(0));
    const st = this.load('sete', { dias: {} });
    const feitos = Object.keys(st.dias || {}).map(Number).filter((n) => st.dias[n] && st.dias[n].feito).sort((a, b) => a - b);
    const prox = feitos.length ? feitos[feitos.length - 1] + 1 : 1;
    const ultimoDia = feitos.length ? st.dias[feitos[feitos.length - 1]].data : null;
    const liberado = prox <= 7 && (prox === 1 || demo || ultimoDia < hoje);
    out.sub = prox > 7 ? 'Concluído' : (feitos.length ? 'Dia ' + Math.min(prox, 7) + ' de 7' : 'Dez minutos por dia, durante uma semana');
    out.progAria = feitos.length + ' de 7 dias feitos';
    out.prog = [1, 2, 3, 4, 5, 6, 7].map((n) => ({ style: 'height: 8px; border-radius: 4px; background: ' + (feitos.indexOf(n) >= 0 ? '#0A6CFF; box-shadow: 0 0 10px rgba(10,108,255,.45)' : (n === prox && liberado ? '#1D1D1F' : '#D2D2D7')) }));
    for (let n = 1; n <= 7; n++) out['ver' + n] = liberado && n === prox;
    out.espera = prox <= 7 && !liberado;
    out.esperaTit = 'O dia ' + prox + ' abre amanhã.';
    out.esperaTxt = 'Um dia por vez. Enquanto isso, o que você montou já está no seu painel.';
    out.pronto = prox > 7;
    out.erro = s.erro || '';
    out.temFeitos = feitos.length > 0;
    out.feitos = feitos.map((n) => ({ t: 'Dia ' + n + '. ' + TIT[n - 1], d: st.dias[n].data.split('-').reverse().slice(0, 2).join('/') }));
    out.podeRecomecar = prox > 7 || demo;
    out.recomecar = () => { if (window.confirm('Recomeçar os 7 dias? O que já foi para o painel continua lá.')) { this.save('sete', { dias: {} }); this.setState({ sel: {}, erro: '' }); } };
    const sel = s.sel || {};
    const pick = (grp, val, multi) => () => {
      const cur = sel[grp];
      let nv;
      if (multi) { const arr = cur || []; nv = arr.indexOf(val) >= 0 ? arr.filter((x) => x !== val) : arr.concat([val]); }
      else nv = cur === val ? null : val;
      this.setState({ sel: Object.assign({}, sel, { [grp]: nv }), erro: '' });
    };
    const chipList = (grp, vals, multi) => vals.map((v) => { const on = multi ? (sel[grp] || []).indexOf(v) >= 0 : sel[grp] === v; return { label: v, cls: on ? 'chip on' : 'chip', sel: on ? 'true' : 'false', pick: pick(grp, v, multi) }; });
    out.areas = chipList('areas', AREAS, true);
    out.horas = chipList('hora', ['Manhã', 'Tarde', 'Noite'], false);
    out.focos = chipList('foco', ['30 min', '1 hora', '2 horas', 'Mais de 2 horas'], false);
    out.diasCasa = chipList('diaCasa', ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'], false);
    const salvar = (n, dados) => {
      const cur = this.load('sete', { dias: {} });
      cur.dias = cur.dias || {};
      cur.dias[n] = Object.assign({ feito: true, data: hoje }, dados);
      if (n === 1) cur.inicio = hoje;
      this.save('sete', cur);
      this.setState({ sel: {}, erro: '' });
      window.scrollTo(0, 0);
    };
    const falta = (msg) => this.setState({ erro: msg });
    const val = (f, k) => String((f.elements[k] && f.elements[k].value) || '').trim();
    out.concluir1 = (e) => { const f = this.form(e); if (!(sel.areas || []).length) return falta('Escolha pelo menos uma área.'); salvar(1, { areas: sel.areas, frase: val(f, 'frase') }); };
    out.concluir2 = (e) => { this.form(e); if (!sel.hora || !sel.foco) return falta('Escolha o horário e o tempo de foco.'); salvar(2, { hora: sel.hora, foco: sel.foco }); };
    out.concluir3 = (e) => {
      const f = this.form(e); const ps = ['p1', 'p2', 'p3'].map((k) => val(f, k)).filter((x) => x);
      if (!ps.length) return falta('Escreva pelo menos uma coisa.');
      const w = this.week(this.dayOf(0)); const fim = this.key(w[6]);
      this.save('tarefas', this.load('tarefas', []).concat(ps.map((p, i) => ({ id: this.uid() + i, label: p, date: fim, alta: true, done: false }))));
      salvar(3, { prioridades: ps });
    };
    out.concluir4 = (e) => {
      const f = this.form(e); const nome = val(f, 'conta'); if (!nome) return falta('Escreva o nome da conta.');
      const dia = parseInt(val(f, 'dia'), 10);
      this.save('fin:contas', this.load('fin:contas', []).concat([{ id: this.uid(), nome: nome, valor: this.num(val(f, 'valor')), dia: dia >= 1 && dia <= 31 ? dia : null }]));
      salvar(4, { conta: nome, dia: dia >= 1 && dia <= 31 ? dia : null });
    };
    out.concluir5 = (e) => { const f = this.form(e); const h = val(f, 'habito'); if (!h) return falta('Escreva o hábito.');
      this.save('habitos', this.load('habitos', []).concat([{ id: this.uid(), label: h }])); salvar(5, { habito: h }); };
    out.concluir6 = (e) => {
      const f = this.form(e); const t = val(f, 'casa'); if (!t || !sel.diaCasa) return falta('Escreva a tarefa e escolha o dia.');
      const i = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'].indexOf(sel.diaCasa);
      this.save('casa:rotina', (this.load('casa:rotina', null) || []).concat([{ id: this.uid(), label: t, dias: [i] }]));
      salvar(6, { casa: t, diaCasa: sel.diaCasa });
    };
    out.concluir7 = (e) => { const f = this.form(e); const a = val(f, 'funcionou'), b = val(f, 'manter'); if (!a && !b) return falta('Escreva pelo menos uma das duas.'); salvar(7, { funcionou: a, manter: b }); };
    // o plano, montado com as respostas
    const d = st.dias || {};
    const plano = [];
    if (d[1]) plano.push({ k: 'O que pesa', v: (d[1].areas || []).join(', ') + (d[1].frase ? '. ' + d[1].frase : '') });
    if (d[2]) plano.push({ k: 'Meu horário', v: 'Rendo mais de ' + (d[2].hora || '').toLowerCase() + '. Cabe ' + d[2].foco + ' de foco por dia.' });
    if (d[3]) plano.push({ k: 'Prioridades', v: (d[3].prioridades || []).join(' · ') });
    if (d[4]) plano.push({ k: 'Dinheiro', v: d[4].conta + (d[4].dia ? ', vence dia ' + d[4].dia : '') });
    if (d[5]) plano.push({ k: 'Hábito', v: d[5].habito });
    const TODO = { Seg: 'toda segunda', Ter: 'toda terça', Qua: 'toda quarta', Qui: 'toda quinta', Sex: 'toda sexta', 'Sáb': 'todo sábado', Dom: 'todo domingo' };
    if (d[6]) plano.push({ k: 'Casa', v: d[6].casa + ', ' + (TODO[d[6].diaCasa] || '') });
    if (d[7]) { if (d[7].funcionou) plano.push({ k: 'Funcionou', v: d[7].funcionou }); if (d[7].manter) plano.push({ k: 'Fica', v: d[7].manter }); }
    out.plano = plano;'''.replace('__TIT__', str([t for t, _ in DIAS]).replace("'", '"')).replace('__AREAS__', str(AREAS7).replace("'", '"')))


# ======================= MÉTODO =======================
REVISAO = ['Olhar o Histórico da semana', 'Escolher as três prioridades da próxima semana', 'Ver as contas que vencem', 'Marcar os hábitos que ficam', 'Separar um tempo para descansar']
met_top = head_row(PILL + h1('Método'), '<span class="stat"><b>{{mRev}}</b>da revisão feita</span>')
met_plano = '''<section class="card">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"><h2 class="h" style="font-weight: 700; font-size: 21px">Meu plano</h2><a href="SeteDias.dc.html" style="font-size: 15px; font-weight: 600; text-decoration: none">{{seteLink}}</a></div>
<sc-if value="{{semPlano}}" hint-placeholder-val="{{true}}"><p class="empty">{{semPlanoTxt}}</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{plano}}" as="p" hint-placeholder-count="0"><li class="row" style="min-height: 50px; gap: 14px; align-items: baseline; padding: 10px 0"><span class="lbl" style="flex: none; width: 120px">{{p.k}}</span><span style="flex: 1; min-width: 0; overflow-wrap: anywhere">{{p.v}}</span></li></sc-for></ul>
</section>'''
met_prio = card('Três prioridades da semana', '''<form class="add" onSubmit="{{addPrio}}"><label class="sr" for="add-prio">Nova prioridade</label><input id="add-prio" name="q" autocomplete="off" placeholder="{{prioPh}}"><button type="submit" class="pill">Adicionar</button></form>
<sc-if value="{{noPrio}}" hint-placeholder-val="{{true}}"><p class="empty">Nenhuma prioridade nesta semana. Três já é bastante.</p></sc-if>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{prio}}" as="t" hint-placeholder-count="0"><li class="row">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}">
<sc-if value="{{t.done}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span><span class="lab done">{{t.label}}</span></sc-if>
<sc-if value="{{t.open}}" hint-placeholder-val="{{true}}"><span class="dot"></span><span class="lab">{{t.label}}</span></sc-if>
</button><button type="button" class="x" onClick="{{t.remove}}" aria-label="Remover {{t.label}}">[[x]]</button></li></sc-for></ul>'''.replace('[[check]]', CHECK).replace('[[x]]', XICON))
met_rev = card('Revisão de domingo', '''<p class="empty" style="margin-top: 8px">Quinze minutos no fim da semana. A lista começa limpa toda segunda.</p>
<ul style="list-style: none; margin: 10px 0 0; padding: 0"><sc-for list="{{rev}}" as="t" hint-placeholder-count="5"><li class="row">
<button type="button" class="chk" onClick="{{t.toggle}}" aria-pressed="{{t.pressed}}">
<sc-if value="{{t.done}}" hint-placeholder-val="{{false}}"><span class="dot on">[[check]]</span><span class="lab done">{{t.label}}</span></sc-if>
<sc-if value="{{t.open}}" hint-placeholder-val="{{true}}"><span class="dot"></span><span class="lab">{{t.label}}</span></sc-if>
</button></li></sc-for></ul>'''.replace('[[check]]', CHECK))
met_main = '\n'.join([met_top, two_cols(met_plano + met_prio, met_rev, '3 1 440px', '2 1 300px')])
MET_JS = logic('{ v: 0 }', r'''
    const days = this.week(this.dayOf(0));
    out.weekLabel = this.weekLabel(days);
    const wk = this.mk(days[0]);
    const st = this.load('sete', { dias: {} });
    const d = st.dias || {};
    const nFeitos = Object.keys(d).filter((n) => d[n] && d[n].feito).length;
    out.seteLink = nFeitos >= 7 ? 'Rever os 7 dias ›' : (nFeitos ? 'Continuar os 7 dias ›' : 'Começar os 7 dias ›');
    const plano = [];
    if (d[2]) plano.push({ k: 'Meu horário', v: 'Rendo mais de ' + (d[2].hora || '').toLowerCase() + '. Cabe ' + d[2].foco + ' de foco por dia.' });
    if (d[4]) plano.push({ k: 'Dinheiro', v: d[4].conta + (d[4].dia ? ', vence dia ' + d[4].dia : '') });
    if (d[5]) plano.push({ k: 'Hábito', v: d[5].habito });
    const TODO = { Seg: 'toda segunda', Ter: 'toda terça', Qua: 'toda quarta', Qui: 'toda quinta', Sex: 'toda sexta', 'Sáb': 'todo sábado', Dom: 'todo domingo' };
    if (d[6]) plano.push({ k: 'Casa', v: d[6].casa + ', ' + (TODO[d[6].diaCasa] || '') });
    if (d[7] && d[7].manter) plano.push({ k: 'Fica', v: d[7].manter });
    out.plano = plano;
    out.semPlano = plano.length === 0;
    out.semPlanoTxt = 'O seu plano nasce no Rumavi de 7 dias. Dez minutos por dia, durante uma semana.';
    const pk = 'metodo:prio:' + wk;
    const prio = this.load(pk, []);
    out.prio = prio.map((t) => ({ label: t.label, done: !!t.done, open: !t.done, pressed: t.done ? 'true' : 'false',
      toggle: () => { this.save(pk, this.load(pk, []).map((x) => x.id === t.id ? Object.assign({}, x, { done: !x.done }) : x)); this.bump(); },
      remove: () => { this.save(pk, this.load(pk, []).filter((x) => x.id !== t.id)); this.bump(); } }));
    out.noPrio = prio.length === 0;
    out.prioPh = prio.length >= 3 ? 'Já são três. Vale terminar uma antes.' : 'Ex.: fechar a proposta';
    out.addPrio = (e) => { const f = this.form(e); const v = String(f.elements.q.value || '').trim(); if (!v || this.load(pk, []).length >= 3) return; f.elements.q.value = ''; this.save(pk, this.load(pk, []).concat([{ id: this.uid(), label: v, done: false }])); this.bump(); };
    const rk = 'metodo:rev:' + wk;
    const rev = this.load(rk, []);
    out.rev = __REV__.map((label, i) => { const on = rev.indexOf(i) >= 0; return { label: label, done: on, open: !on, pressed: on ? 'true' : 'false',
      toggle: () => { const r = this.load(rk, []); this.save(rk, r.indexOf(i) >= 0 ? r.filter((x) => x !== i) : r.concat([i])); this.bump(); } }; });
    out.mRev = rev.length + ' de ' + __NREV__;'''.replace('__REV__', str(REVISAO).replace("'", '"')).replace('__NREV__', str(len(REVISAO))))

PAGES = [
    ('Habitos.dc.html', 'Hábitos', hab_main, HAB_JS, 1000),
    ('Financas.dc.html', 'Finanças', fin_main, FIN_JS, 1300),
    ('Casa.dc.html', 'Casa', casa_main, CASA_JS, 1150),
    ('SeteDias.dc.html', 'Rumavi de 7 dias', sete_main, SETE_JS, 1000),
    ('Metodo.dc.html', 'Método', met_main, MET_JS, 950),
]

if __name__ == '__main__':
    from palette_orbita import apply as _pal
    for file, title, main, lg, h in PAGES:
        html = page(file, title, main, lg, h)
        open(os.path.join(OUT, file), 'w', encoding='utf-8').write(_pal(html))
        print(file, len(html))
