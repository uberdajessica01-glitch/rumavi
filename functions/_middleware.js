import { avisar } from '../lib/push.js';

// Trava do Rumavi: o painel só abre com usuário e senha.
// A conta da dona fica nas variáveis secretas USUARIO e SENHA do Cloudflare (nunca no código).
// A conta demo (demo / 123456789) abre tudo zerado, com dados separados.

const PROTEGIDAS = ['/painel', '/trabalho', '/financas', '/estudo', '/saude', '/casa', '/habitos', '/metodo', '/historico', '/sete-dias', '/conta'];
const DEMO_USER = 'demo';
const DEMO_PASS = '123456789';
const DIAS = 30;

const enc = new TextEncoder();

async function assinar(chave, texto) {
  const k = await crypto.subtle.importKey('raw', enc.encode(chave), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', k, enc.encode(texto));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function igual(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

function cookies(req) {
  const out = {};
  (req.headers.get('Cookie') || '').split(';').forEach((p) => {
    const i = p.indexOf('=');
    if (i > 0) out[p.slice(0, i).trim()] = decodeURIComponent(p.slice(i + 1).trim());
  });
  return out;
}

async function senhaGuardada(env) {
  if (!env.DADOS) return null;
  return await env.DADOS.get('conta:senha', 'json');
}

async function pbkdf2(senha, salt) {
  const k = await crypto.subtle.importKey('raw', enc.encode(senha), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', salt: enc.encode(salt), iterations: 100000, hash: 'SHA-256' }, k, 256);
  return [...new Uint8Array(bits)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function senhaConfere(env, senha) {
  const g = await senhaGuardada(env);
  if (g && g.hash && g.salt) return igual(await pbkdf2(senha, g.salt), g.hash);
  return !!env.SENHA && igual(senha, env.SENHA);
}

async function chave(env) {
  const g = await senhaGuardada(env);
  return 'rumavi|' + (env.USUARIO || '') + '|' + (g && g.hash ? g.hash : (env.SENHA || ''));
}

async function sessao(req, env) {
  const v = cookies(req).rumavi_sessao;
  if (!v) return null;
  const [modo, exp, sig] = v.split('.');
  if (!modo || !exp || !sig || Number(exp) < Date.now()) return null;
  if (modo !== 'dono' && modo !== 'demo') return null;
  if (modo === 'dono' && !env.SENHA) return null;
  const ok = igual(sig, await assinar(await chave(env), modo + '.' + exp));
  return ok ? modo : null;
}

function redirecionar(para, headers) {
  const h = new Headers(headers || {});
  h.set('Location', para);
  h.set('Cache-Control', 'no-store');
  return new Response(null, { status: 303, headers: h });
}

const LIMITE = 8;

function destino(v) {
  const p = String(v || '').replace(/\/$/, '');
  return PROTEGIDAS.includes(p) ? p : '/painel';
}

// trocar a senha: só a dona, conferindo a atual
async function trocarSenha(req, env) {
  const volta = (c) => redirecionar('/conta?r=' + c);
  if ((await sessao(req, env)) !== 'dono') return volta('demo');
  if (!env.DADOS) return volta('erro');
  const ip = req.headers.get('CF-Connecting-IP') || 'local';
  const tk = 'tent:' + ip;
  const tent = Number(await env.DADOS.get(tk)) || 0;
  if (tent >= LIMITE) return volta('bloqueado');
  const form = await req.formData().catch(() => null);
  const atual = String((form && form.get('atual')) || '');
  const nova = String((form && form.get('nova')) || '');
  const conf = String((form && form.get('confirma')) || '');
  if (!(await senhaConfere(env, atual))) { await env.DADOS.put(tk, String(tent + 1), { expirationTtl: 900 }); await new Promise((r) => setTimeout(r, 900)); return volta('atual'); }
  if (nova.length < 8) return volta('curta');
  if (nova !== conf) return volta('diferente');
  const salt = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, '0')).join('');
  await env.DADOS.put('conta:senha', JSON.stringify({ salt: salt, hash: await pbkdf2(nova, salt), em: Date.now() }));
  // a sessão antiga deixa de valer; esta continua com uma nova assinatura
  const exp = Date.now() + DIAS * 864e5;
  const sig = await assinar(await chave(env), 'dono.' + exp);
  const h = new Headers();
  const base = '; Path=/; Max-Age=' + DIAS * 86400 + '; Secure; SameSite=Lax';
  h.append('Set-Cookie', 'rumavi_sessao=dono.' + exp + '.' + sig + base + '; HttpOnly');
  h.append('Set-Cookie', 'rumavi_modo=dono' + base);
  h.set('Location', '/conta?r=ok');
  h.set('Cache-Control', 'no-store');
  return new Response(null, { status: 303, headers: h });
}

async function entrar(req, env) {
  const ip = req.headers.get('CF-Connecting-IP') || 'local';
  const tk = 'tent:' + ip;
  const tent = env.DADOS ? Number(await env.DADOS.get(tk)) || 0 : 0;
  const form = await req.formData().catch(() => null);
  const para = destino(form && form.get('para'));
  const q = para !== '/painel' ? '&para=' + encodeURIComponent(para) : '';
  if (tent >= LIMITE) return redirecionar('/entrar?erro=2' + q);
  const user = String((form && form.get('usuario')) || '').trim().replace(/^@/, '').toLowerCase();
  const pass = String((form && form.get('senha')) || '');
  let modo = null;
  const dono = String(env.USUARIO || '').replace(/^@/, '').toLowerCase();
  if (dono && igual(user, dono) && (await senhaConfere(env, pass))) modo = 'dono';
  else if (igual(user, DEMO_USER) && igual(pass, DEMO_PASS)) modo = 'demo';
  if (!modo) {
    if (env.DADOS) await env.DADOS.put(tk, String(tent + 1), { expirationTtl: 900 });
    await new Promise((r) => setTimeout(r, 900));
    if (tent + 1 >= LIMITE) return redirecionar('/entrar?erro=2' + q);
    return redirecionar('/entrar?erro=1' + q);
  }
  if (env.DADOS && tent) await env.DADOS.delete(tk);
  const exp = Date.now() + DIAS * 864e5;
  const sig = await assinar(await chave(env), modo + '.' + exp);
  const h = new Headers();
  const base = '; Path=/; Max-Age=' + DIAS * 86400 + '; Secure; SameSite=Lax';
  h.append('Set-Cookie', 'rumavi_sessao=' + modo + '.' + exp + '.' + sig + base + '; HttpOnly');
  h.append('Set-Cookie', 'rumavi_modo=' + modo + base);
  return redirecionar(para, h);
}

function sair() {
  const h = new Headers();
  h.append('Set-Cookie', 'rumavi_sessao=; Path=/; Max-Age=0; Secure; SameSite=Lax; HttpOnly');
  h.append('Set-Cookie', 'rumavi_modo=; Path=/; Max-Age=0; Secure; SameSite=Lax');
  return redirecionar('/entrar', h);
}

// Dados da dona guardados na nuvem: cada chave com valor e hora da mudança; vence a mais nova.
async function dados(req, env) {
  const json = (o, st) => new Response(JSON.stringify(o), { status: st || 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
  if ((await sessao(req, env)) !== 'dono') return json({ erro: 'sem acesso' }, 401);
  if (!env.DADOS) return json({ erro: 'sem armazenamento' }, 501);
  const atual = (await env.DADOS.get('dono', 'json')) || {};
  if (req.method === 'GET') return json(atual);
  if (req.method !== 'PUT') return json({ erro: 'método' }, 405);
  const novo = await req.json().catch(() => null);
  if (!novo || typeof novo !== 'object') return json({ erro: 'formato' }, 400);
  let mudou = false;
  for (const k of Object.keys(novo)) {
    const e = novo[k];
    if (k.indexOf('rumavi:') !== 0 || !e || typeof e.t !== 'number') continue;
    if (e.v != null && typeof e.v !== 'string') continue;
    if (!atual[k] || (atual[k].t || 0) < e.t) { atual[k] = { v: e.v == null ? null : e.v, t: e.t }; mudou = true; }
  }
  if (mudou) await env.DADOS.put('dono', JSON.stringify(atual));
  return json({ ok: true });
}

// Lembretes no celular
const json2 = (o, st) => new Response(JSON.stringify(o), { status: st || 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
async function push(req, env, p) {
  if ((await sessao(req, env)) !== 'dono') return json2({ erro: 'sem acesso' }, 401);
  if (!env.DADOS || !env.VAPID_PRIVATE) return json2({ erro: 'indisponível' }, 501);
  const corpo = await req.json().catch(() => ({}));
  const token = String(corpo.token || '');
  if (!/^[a-f0-9]{32}$/.test(token)) return json2({ erro: 'token' }, 400);
  const subs = (await env.DADOS.get('push:subs', 'json')) || {};
  if (p === '/api/push/teste') {
    const sub = subs[token];
    if (!sub) return json2({ erro: 'não ativado' }, 404);
    const st = await avisar(env, token, sub, [{ titulo: 'Lembretes ligados', texto: 'É assim que eu aviso. Pode fechar.', url: '/conta', tag: 'teste' }]);
    return json2({ ok: st >= 200 && st < 300, status: st });
  }
  if (req.method === 'DELETE') { delete subs[token]; await env.DADOS.put('push:subs', JSON.stringify(subs)); return json2({ ok: true }); }
  if (req.method !== 'POST') return json2({ erro: 'método' }, 405);
  const sb = corpo.sub || {};
  if (!sb.endpoint || !/^https:\/\//.test(sb.endpoint)) return json2({ erro: 'inscrição' }, 400);
  const pr = corpo.prefs || {};
  subs[token] = { endpoint: sb.endpoint, tz: String(corpo.tz || 'America/Sao_Paulo').slice(0, 60),
    prefs: { med: pr.med !== false, hab: pr.hab !== false, contas: pr.contas !== false, horaContas: /^\d{2}:\d{2}$/.test(pr.horaContas || '') ? pr.horaContas : '09:00' }, em: Date.now() };
  await env.DADOS.put('push:subs', JSON.stringify(subs));
  return json2({ ok: true, prefs: subs[token].prefs });
}
// o celular busca o aviso quando acorda; o token é o segredo de cada aparelho
async function avisos(req, env, url) {
  const t = String(url.searchParams.get('t') || '');
  if (!env.DADOS || !/^[a-f0-9]{32}$/.test(t)) return json2([]);
  if (url.searchParams.get('prefs')) {
    const subs = (await env.DADOS.get('push:subs', 'json')) || {};
    return json2(subs[t] ? { ativo: true, prefs: subs[t].prefs } : { ativo: false });
  }
  const k = 'push:fila:' + t;
  const fila = (await env.DADOS.get(k, 'json')) || [];
  if (fila.length) await env.DADOS.delete(k);
  return json2(fila);
}

export async function onRequest(ctx) {
  const { request, env } = ctx;
  const url = new URL(request.url);
  const p = url.pathname.replace(/\/index\.html$/, '').replace(/\/$/, '') || '/';

  if (p === '/api/entrar' && request.method === 'POST') return entrar(request, env);
  if (p === '/api/sair') return sair();
  if (p === '/api/dados') return dados(request, env);
  if (p === '/api/senha' && request.method === 'POST') return trocarSenha(request, env);
  if (p === '/api/push' || p === '/api/push/teste') return push(request, env, p);
  if (p === '/api/avisos') return avisos(request, env, url);

  if (PROTEGIDAS.includes(p)) {
    const modo = await sessao(request, env);
    if (!modo) return redirecionar(p === '/painel' ? '/entrar' : '/entrar?para=' + encodeURIComponent(p));
    const res = await ctx.next();
    const r = new Response(res.body, res);
    r.headers.set('Cache-Control', 'no-store');
    return r;
  }
  if (p === '/entrar' && (await sessao(request, env))) return redirecionar(destino(url.searchParams.get('para')));
  return ctx.next();
}
