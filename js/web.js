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


// Hero: carrusel de ejemplos (puntos, barra de tiempo, pausa al pasar el ratón; sin rotación automática si se pide menos movimiento)
(function(){var r=document.querySelector(".ilus");if(!r)return;var e=r.querySelectorAll(".ej"),d=r.querySelectorAll(".ej-dot"),b=r.querySelector(".ej-barra i"),c=r.querySelector(".ej-cuenta");if(e.length<2)return;var i=0,t=null,quieto=matchMedia("(prefers-reduced-motion: reduce)").matches,pausa=false;function arranca(){clearTimeout(t);if(quieto||pausa)return;if(b){b.classList.remove("corre");void b.offsetWidth;b.classList.add("corre")}t=setTimeout(function(){ir(i+1)},6000)}function ir(n){e[i].classList.remove("activo");d[i].classList.remove("activo");d[i].setAttribute("aria-selected","false");i=(n+e.length)%e.length;e[i].classList.add("activo");d[i].classList.add("activo");d[i].setAttribute("aria-selected","true");if(c)c.textContent=(i+1)+" / "+e.length;arranca()}d.forEach(function(x,k){x.addEventListener("click",function(){ir(k)})});r.addEventListener("mouseenter",function(){pausa=true;clearTimeout(t)});r.addEventListener("mouseleave",function(){pausa=false;arranca()});arranca()})();

// Casos «Muy pronto»: al marcar la casilla, ofrecer la newsletter
(function(){var m=document.getElementById("avisoModal");if(!m)return;var b=document.getElementById("avisoBtn"),t=document.getElementById("avisoCaso"),base=b.getAttribute("href"),ult=null;function cierra(){m.hidden=true;if(ult)ult.focus()}document.querySelectorAll(".casilla.avisame").forEach(function(x){x.addEventListener("click",function(){ult=x;x.classList.add("marcada");x.setAttribute("aria-pressed","true");t.textContent="caso "+x.dataset.caso+" ("+x.dataset.titulo+")";b.href=base+(base.indexOf("?")<0?"?":"&")+"utm_source=web&utm_medium=casilla&utm_campaign=caso-"+x.dataset.caso;m.hidden=false;b.focus()})});m.addEventListener("click",function(ev){if(ev.target===m||ev.target.closest(".aviso-cerrar,.aviso-no"))cierra()});document.addEventListener("keydown",function(ev){if(ev.key==="Escape"&&!m.hidden)cierra()})})();

// Pie: año siempre al día
document.querySelectorAll('.anio').forEach(function(x){x.textContent=new Date().getFullYear()});
