// IA en Prácticas · JS mínimo y opcional (sin él, la web funciona: el vídeo enlaza a YouTube y el prompt se puede seleccionar).
// 1) Fachada de vídeo: el iframe (youtube-nocookie) solo se carga al hacer clic. Sin clic, YouTube no recibe nada.
document.querySelectorAll('.video[data-video-id]').forEach(function (v) {
  var id = v.dataset.videoId, b = v.querySelector('button');
  if (!b || !id || id === 'PENDIENTE') return;
  b.addEventListener('click', function (e) {
    e.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0';
    f.title = v.dataset.titulo || 'Vídeo';
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    f.allowFullscreen = true;
    v.innerHTML = ''; v.appendChild(f);
  });
});
// 2) Botón «Copiar» de los prompts
document.querySelectorAll('[data-copiar]').forEach(function (b) {
  b.hidden = false;
  b.addEventListener('click', function () {
    var t = document.getElementById(b.dataset.copiar).innerText;
    navigator.clipboard.writeText(t).then(function () { var o = b.textContent; b.textContent = '¡Copiado!'; setTimeout(function () { b.textContent = o; }, 1600); });
  });
});
// 3) Menú hamburguesa (móvil). Sin JS, el menú se ve siempre (la clase .js se pone en <head>).
(function () {
  var b = document.querySelector('.menu-btn'), m = document.getElementById('menu');
  if (!b || !m) return;
  function cierra() { m.classList.remove('abierto'); b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-label', 'Abrir menú'); }
  b.addEventListener('click', function () {
    var abre = !m.classList.contains('abierto');
    m.classList.toggle('abierto', abre);
    b.setAttribute('aria-expanded', abre ? 'true' : 'false');
    b.setAttribute('aria-label', abre ? 'Cerrar menú' : 'Abrir menú');
  });
  m.addEventListener('click', function (e) { if (e.target.closest('a')) cierra(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && m.classList.contains('abierto')) { cierra(); b.focus(); } });
})();
// 4) Botón «Volver arriba»: aparece al bajar más de 600 px; scroll suave salvo prefers-reduced-motion.
(function () {
  var b = document.querySelector('.arriba');
  if (!b) return;
  var quieto = window.matchMedia('(prefers-reduced-motion: reduce)');
  function mira() { b.classList.toggle('visible', window.scrollY > 600); }
  window.addEventListener('scroll', mira, { passive: true }); mira();
  b.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: quieto.matches ? 'auto' : 'smooth' });
    var s = document.querySelector('.marca'); if (s) s.focus({ preventScroll: true });
  });
})();

// Hero: rota los ejemplos cada 6 s (si el usuario no pide menos movimiento)
(function(){var e=document.querySelectorAll(".ilus .ej");if(e.length<2||matchMedia("(prefers-reduced-motion: reduce)").matches)return;var i=0;setInterval(function(){e[i].classList.remove("activo");i=(i+1)%e.length;e[i].classList.add("activo")},6000)})();
