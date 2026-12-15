// IA en Prácticas · consentimiento de cookies y Google Analytics 4 (Consent Mode v2).
// Nada de Google se pide ni se carga hasta que la persona pulsa «Aceptar».
// Elección en localStorage con fecha; caduca a los 6 meses y se vuelve a preguntar.
(function () {
  var ID = 'G-HEE062PCVQ', CLAVE = 'iaep_consentimiento', CADUCA = 183 * 24 * 3600 * 1000;
  var banner = document.getElementById('cookies');
  if (!banner) return;
  var origen = null;   // elemento que abrió el banner (para devolverle el foco)

  function lee() {
    try {
      var v = JSON.parse(localStorage.getItem(CLAVE) || 'null');
      if (!v || (v.v !== 'aceptar' && v.v !== 'rechazar') || !v.t || Date.now() - v.t > CADUCA) return null;
      return v.v;
    } catch (e) { return null; }
  }
  function guarda(v) { try { localStorage.setItem(CLAVE, JSON.stringify({ v: v, t: Date.now() })); } catch (e) {} }

  function cargaAnalytics() {
    if (window.__iaepGA) return;
    window.__iaepGA = true;
    window['ga-disable-' + ID] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    gtag('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gtag('consent', 'update', { analytics_storage: 'granted' });   // la publicidad sigue denegada siempre
    gtag('js', new Date());
    gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }

  function borraCookiesGA() {
    var partes = location.hostname.split('.'), dominios = [''];
    for (var i = 0; i < partes.length - 1; i++) dominios.push('.' + partes.slice(i).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n === '_ga' || n.indexOf('_ga_') === 0) {
        dominios.forEach(function (d) {
          document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (d ? '; domain=' + d : '');
        });
      }
    });
  }

  function retira() {
    window['ga-disable-' + ID] = true;
    if (window.gtag && window.__iaepGA) window.gtag('consent', 'update', { analytics_storage: 'denied' });
    borraCookiesGA();
  }

  function muestra(desdeBoton) {
    banner.hidden = false;
    document.documentElement.classList.add('con-cookies');
    if (desdeBoton) { var b = banner.querySelector('button'); if (b) b.focus(); }
  }
  function oculta() {
    banner.hidden = true;
    document.documentElement.classList.remove('con-cookies');
    if (origen) { origen.focus(); origen = null; }
  }

  banner.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-cookies]');
    if (!b) return;
    var antes = lee(), v = b.getAttribute('data-cookies');
    guarda(v);
    if (v === 'aceptar') cargaAnalytics();
    else if (antes === 'aceptar' || window.__iaepGA) retira();
    else borraCookiesGA();
    oculta();
  });
  banner.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && origen) oculta();   // Escape solo cierra si se abrió desde el pie (ya hay una elección)
  });
  document.querySelectorAll('.pref-cookies').forEach(function (a) {
    a.addEventListener('click', function (ev) { ev.preventDefault(); origen = a; muestra(true); });
  });

  var eleccion = lee();
  if (eleccion === 'aceptar') cargaAnalytics();
  else if (eleccion === null) muestra(false);
  if (location.hash === '#preferencias') { origen = document.querySelector('.pref-cookies'); muestra(true); }
})();
