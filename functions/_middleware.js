// Trava do Rumavi: o painel só abre com usuário e senha.
// A conta da dona fica nas variáveis secretas USUARIO e SENHA do Cloudflare (nunca no código).
// A conta demo (demo / 123456789) abre tudo zerado, com dados separados.

const PROTEGIDAS = ['/painel', '/trabalho', '/financas', '/estudo', '/saude', '/casa', '/habitos', '/metodo', '/historico'];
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

function chave(env) { return 'rumavi|' + (env.USUARIO || '') + '|' + (env.SENHA || ''); }

async function sessao(req, env) {
  const v = cookies(req).rumavi_sessao;
  if (!v) return null;
  const [modo, exp, sig] = v.split('.');
  if (!modo || !exp || !sig || Number(exp) < Date.now()) return null;
  if (modo !== 'dono' && modo !== 'demo') return null;
  if (modo === 'dono' && !env.SENHA) return null;
  const ok = igual(sig, await assinar(chave(env), modo + '.' + exp));
  return ok ? modo : null;
}

function redirecionar(para, headers) {
  const h = new Headers(headers || {});
  h.set('Location', para);
  h.set('Cache-Control', 'no-store');
  return new Response(null, { status: 303, headers: h });
}

const LIMITE = 8;

async function entrar(req, env) {
  const ip = req.headers.get('CF-Connecting-IP') || 'local';
  const tk = 'tent:' + ip;
  const tent = env.DADOS ? Number(await env.DADOS.get(tk)) || 0 : 0;
  if (tent >= LIMITE) return redirecionar('/entrar?erro=2');
  const form = await req.formData().catch(() => null);
  const user = String((form && form.get('usuario')) || '').trim().replace(/^@/, '').toLowerCase();
  const pass = String((form && form.get('senha')) || '');
  let modo = null;
  const dono = String(env.USUARIO || '').replace(/^@/, '').toLowerCase();
  if (dono && env.SENHA && igual(user, dono) && igual(pass, env.SENHA)) modo = 'dono';
  else if (igual(user, DEMO_USER) && igual(pass, DEMO_PASS)) modo = 'demo';
  if (!modo) {
    if (env.DADOS) await env.DADOS.put(tk, String(tent + 1), { expirationTtl: 900 });
    await new Promise((r) => setTimeout(r, 900));
    if (tent + 1 >= LIMITE) return redirecionar('/entrar?erro=2');
    return redirecionar('/entrar?erro=1');
  }
  if (env.DADOS && tent) await env.DADOS.delete(tk);
  const exp = Date.now() + DIAS * 864e5;
  const sig = await assinar(chave(env), modo + '.' + exp);
  const h = new Headers();
  const base = '; Path=/; Max-Age=' + DIAS * 86400 + '; Secure; SameSite=Lax';
  h.append('Set-Cookie', 'rumavi_sessao=' + modo + '.' + exp + '.' + sig + base + '; HttpOnly');
  h.append('Set-Cookie', 'rumavi_modo=' + modo + base);
  return redirecionar('/painel', h);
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

export async function onRequest(ctx) {
  const { request, env } = ctx;
  const url = new URL(request.url);
  const p = url.pathname.replace(/\/index\.html$/, '').replace(/\/$/, '') || '/';

  if (p === '/api/entrar' && request.method === 'POST') return entrar(request, env);
  if (p === '/api/sair') return sair();
  if (p === '/api/dados') return dados(request, env);

  if (PROTEGIDAS.includes(p)) {
    const modo = await sessao(request, env);
    if (!modo) return redirecionar('/entrar');
    const res = await ctx.next();
    const r = new Response(res.body, res);
    r.headers.set('Cache-Control', 'no-store');
    return r;
  }
  if (p === '/entrar' && (await sessao(request, env))) return redirecionar('/painel');
  return ctx.next();
}
