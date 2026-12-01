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
