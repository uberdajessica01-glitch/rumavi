// Envio de notificações (Web Push) sem conteúdo: o celular acorda e busca o aviso em /api/avisos.
// Assim não precisa criptografar a mensagem; só assinar o pedido (VAPID).
const enc = new TextEncoder();
const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

export async function enviarPush(endpoint, env) {
  const aud = new URL(endpoint).origin;
  const h = b64u(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
  const p = b64u(enc.encode(JSON.stringify({ aud: aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: 'https://rumavi.pages.dev' })));
  const jwk = JSON.parse(env.VAPID_PRIVATE);
  const key = await crypto.subtle.importKey('jwk', { kty: jwk.kty, crv: jwk.crv, x: jwk.x, y: jwk.y, d: jwk.d }, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc.encode(h + '.' + p));
  let r;
  try { r = await fetch(endpoint, { method: 'POST', headers: { TTL: '86400', Urgency: 'high', Authorization: 'vapid t=' + h + '.' + p + '.' + b64u(sig) + ', k=' + env.VAPID_PUBLIC, 'Content-Length': '0' } }); } catch (e) { return 0; }
  return r.status;
}

// coloca avisos na fila do aparelho e acorda o aparelho
export async function avisar(env, token, sub, itens) {
  const k = 'push:fila:' + token;
  const fila = (await env.DADOS.get(k, 'json')) || [];
  await env.DADOS.put(k, JSON.stringify(fila.concat(itens).slice(-20)), { expirationTtl: 7 * 86400 });
  const st = await enviarPush(sub.endpoint, env);
  return st;
}
