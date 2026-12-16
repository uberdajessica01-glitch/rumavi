// Baixar o Rumavi no celular: botão de instalar no Android e passo a passo no iPhone.
(function () {
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(function () {});
  var standalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  if (standalone) return;
  var ua = navigator.userAgent;
  var ios = /iphone|ipad|ipod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var android = /android/i.test(ua);
  if (!ios && !android) return;
  var FECHADO = 'rumavi-app:fechado';
  var pedido = null;
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); pedido = e; atualizar(); });
  window.addEventListener('appinstalled', function () { var b = document.getElementById('rv-instalar'); if (b) b.remove(); });

  var css = '#rv-instalar{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:9999;font-family:Inter,-apple-system,system-ui,sans-serif;color:#1F2042;' +
    'background:rgba(255,255,255,.82);-webkit-backdrop-filter:blur(24px) saturate(140%);backdrop-filter:blur(24px) saturate(140%);border:1px solid rgba(255,255,255,.9);border-radius:22px;' +
    'box-shadow:0 18px 44px rgba(40,50,120,.25);padding:14px 14px 14px 16px;max-width:520px;margin:0 auto}' +
    '#rv-instalar,#rv-instalar *{box-sizing:border-box}#rv-instalar button{width:auto;margin:0;box-shadow:none;letter-spacing:normal}#rv-instalar .t{display:flex;align-items:center;gap:12px}#rv-instalar b{display:block;font-size:15px}#rv-instalar small{display:block;font-size:13px;color:#4A4C74;line-height:1.35}' +
    '#rv-instalar .ok{flex:none;min-height:40px;padding:0 16px;border:0;border-radius:980px;background:#5552CC;color:#fff;font:inherit;font-weight:700;font-size:14px;cursor:pointer}' +
    '#rv-instalar .x{flex:none;width:32px;height:32px;border:0;background:none;color:#4A4C74;font-size:20px;cursor:pointer;line-height:1}' +
    '#rv-instalar ol{margin:12px 0 2px;padding-left:22px;font-size:14px;line-height:1.5}#rv-instalar ol li{margin:4px 0}';

  function passos() {
    if (ios) return '<li>Toque em <b style="display:inline">Compartilhar</b> (o quadrado com a seta para cima) na barra do navegador.</li><li>Role e escolha <b style="display:inline">Adicionar à Tela de Início</b>.</li><li>Toque em <b style="display:inline">Adicionar</b>. O Rumavi aparece junto dos seus apps.</li>';
    return '<li>Toque no menu do navegador (os três pontinhos).</li><li>Escolha <b style="display:inline">Instalar app</b> ou <b style="display:inline">Adicionar à tela inicial</b>.</li><li>Confirme. O Rumavi aparece junto dos seus apps.</li>';
  }
  function atualizar() {
    var b = document.getElementById('rv-instalar');
    if (b) b.querySelector('.ok').textContent = pedido ? 'Instalar' : 'Como baixar';
  }
  function mostrar(forcar) {
    if (document.getElementById('rv-instalar')) return;
    if (!forcar) { try { var f = Number(localStorage.getItem(FECHADO)); if (f && Date.now() - f < 5 * 864e5) return; } catch (e) {} }
    var st = document.createElement('style'); st.textContent = window.rvCss ? window.rvCss(css) : css; document.head.appendChild(st);
    var b = document.createElement('div'); b.id = 'rv-instalar'; b.setAttribute('role', 'dialog'); b.setAttribute('aria-label', 'Baixar o Rumavi no celular');
    b.innerHTML = '<div class="t"><img src="/icon-192.png" alt="" width="44" height="44" style="border-radius:11px;flex:none"><div style="flex:1;min-width:0"><b>Baixe o Rumavi no celular</b><small>Abre como app, direto da tela de início.</small></div>' +
      '<button type="button" class="ok">' + (pedido ? 'Instalar' : 'Como baixar') + '</button><button type="button" class="x" aria-label="Fechar">×</button></div>';
    document.body.appendChild(b);
    b.querySelector('.x').onclick = function () { try { localStorage.setItem(FECHADO, String(Date.now())); } catch (e) {} b.remove(); };
    b.querySelector('.ok').onclick = function () {
      if (pedido) { pedido.prompt(); pedido.userChoice.then(function (c) { if (c.outcome === 'accepted') b.remove(); pedido = null; atualizar(); }); return; }
      if (!b.querySelector('ol')) { var ol = document.createElement('ol'); ol.innerHTML = passos(); b.appendChild(ol); }
    };
  }
  window.rumaviInstalar = function () { mostrar(true); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(mostrar, 800); });
  else setTimeout(mostrar, 800);
})();
