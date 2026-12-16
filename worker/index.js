// Rumavi · lembretes. Roda a cada 5 minutos, olha os dados da dona e manda os avisos do horário.
import { avisar } from '../lib/push.js';

function agora(tz) {
  const f = new Intl.DateTimeFormat('en-CA', { timeZone: tz || 'America/Sao_Paulo', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' });
  const o = {};
  f.formatToParts(new Date()).forEach((x) => { o[x.type] = x.value; });
  const wd = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(o.weekday);
  return { y: +o.year, m: +o.month, d: +o.day, min: (+o.hour) * 60 + (+o.minute), idx: wd };
}
const pad = (n) => String(n).padStart(2, '0');
const brl = (v) => (Number(v) || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const hm = (s) => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(s || '')); return m ? (+m[1]) * 60 + (+m[2]) : null; };

function ler(dados, k, d) { try { const e = dados['rumavi:' + k]; return e && e.v != null ? JSON.parse(e.v) : d; } catch (e) { return d; } }

// o que vence entre "desde" e "ate" (minutos do dia)
function devidos(dados, t, desde, ate, prefs) {
  const out = [];
  const dentro = (x) => x != null && x > desde && x <= ate;
  const seg = new Date(Date.UTC(t.y, t.m - 1, t.d - t.idx));
  const mk = seg.getUTCFullYear() + '-' + (seg.getUTCMonth() + 1) + '-' + seg.getUTCDate();
  const hoje = t.y + '-' + pad(t.m) + '-' + pad(t.d);
  if (prefs.med !== false) {
    const marks = ler(dados, 'meds:' + mk, {});
    ler(dados, 'medicamentos', []).forEach((m) => {
      if (dentro(hm(m.hora)) && (marks[m.id] || []).indexOf(t.idx) < 0) out.push({ chave: 'med:' + m.id + ':' + hoje, titulo: 'Hora do remédio', texto: m.label + '. Marque quando tomar.', url: '/saude', tag: 'med-' + m.id });
    });
  }
  if (prefs.hab !== false) {
    const marks = ler(dados, 'hab:' + mk, {});
    ler(dados, 'habitos', []).forEach((h) => {
      if (dentro(hm(h.hora)) && (marks[h.id] || []).indexOf(t.idx) < 0) out.push({ chave: 'hab:' + h.id + ':' + hoje, titulo: 'Seu hábito de hoje', texto: h.label + '.', url: '/habitos', tag: 'hab-' + h.id });
    });
  }
  if (prefs.contas !== false && dentro(hm(prefs.horaContas || '09:00'))) {
    const ym = t.y + '-' + pad(t.m);
    const pagas = ler(dados, 'fin:pagas:' + ym, []);
    const ultimo = new Date(Date.UTC(t.y, t.m, 0)).getUTCDate();
    ler(dados, 'fin:contas', []).forEach((c) => {
      if (!c.dia || pagas.indexOf(c.id) >= 0) return;
      const dia = Math.min(c.dia, ultimo);
      const falta = dia - t.d;
      if (falta === 0 || falta === 1) out.push({ chave: 'conta:' + c.id + ':' + hoje, titulo: falta === 0 ? 'Conta vence hoje' : 'Conta vence amanhã', texto: c.nome + (c.valor ? ', ' + brl(c.valor) : '') + '.', url: '/financas', tag: 'conta-' + c.id });
    });
  }
  return out;
}

export default {
  async scheduled(event, env, ctx) { ctx.waitUntil(rodar(env)); },
  async fetch() { return new Response('Rumavi lembretes', { status: 200 }); },
};

async function rodar(env) {
  const subs = (await env.DADOS.get('push:subs', 'json')) || {};
  const tokens = Object.keys(subs);
  if (!tokens.length) return;
  const dados = (await env.DADOS.get('dono', 'json')) || {};
  const ultimaVez = Number(await env.DADOS.get('push:ultima')) || (Date.now() - 5 * 60000);
  const agoraMs = Date.now();
  const passou = Math.min(30, Math.max(1, Math.round((agoraMs - ultimaVez) / 60000)));
  await env.DADOS.put('push:ultima', String(agoraMs));
  let mudou = false;
  for (const tk of tokens) {
    const sub = subs[tk];
    const t = agora(sub.tz);
    const desde = t.min - passou;
    const enviadosK = 'push:enviado:' + tk + ':' + t.y + '-' + t.m + '-' + t.d;
    const enviados = (await env.DADOS.get(enviadosK, 'json')) || [];
    const novos = devidos(dados, t, desde, t.min, sub.prefs || {}).filter((x) => enviados.indexOf(x.chave) < 0);
    if (!novos.length) continue;
    const st = await avisar(env, tk, sub, novos.map((x) => ({ titulo: x.titulo, texto: x.texto, url: x.url, tag: x.tag })));
    if (st === 404 || st === 410) { delete subs[tk]; mudou = true; continue; }
    await env.DADOS.put(enviadosK, JSON.stringify(enviados.concat(novos.map((x) => x.chave))), { expirationTtl: 3 * 86400 });
  }
  if (mudou) await env.DADOS.put('push:subs', JSON.stringify(subs));
}
