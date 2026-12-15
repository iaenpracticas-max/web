# -*- coding: utf-8 -*-
"""Genera la web estática de IA en Prácticas desde web/casos.json (python del sistema, solo biblioteca estándar).
Publicar un caso nuevo = completar su entrada en casos.json (estado "publicable", miniatura, resumen, prompt...) y ejecutar:
    python web/_build/generar.py
Genera: index.html, niveles.html, sobre.html, aviso-legal.html, privacidad.html, cookies.html, 404.html,
casos/<slug>/index.html, sitemap.xml, robots.txt y CNAME."""
import html, json, os, re, sys
from datetime import date
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
D = json.loads((WEB / "casos.json").read_text(encoding="utf-8"))
SITIO = D["sitio"].rstrip("/")
HOY = date.today().isoformat()
e = lambda s: html.escape(str(s or ""), quote=True)
VER = __import__("time").strftime("%Y%m%d%H%M")
AVISO = "Canal independiente, sin relación con Anthropic. Claude es una marca de Anthropic, PBC. Las demás marcas pertenecen a sus titulares."
TITULAR = "Sabina Escola Ruiz"
LEGAL_FECHA = "2026-12-01"   # cambiar solo cuando cambie el texto legal (antes: fecha de cada regeneración)
COOKIES_FECHA = "2026-12-15"   # privacidad y cookies: alta de Google Analytics 4 con banner de consentimiento
GA_ID = "G-HEE062PCVQ"
PEND = lambda t: f'<span class="pendiente">[PENDIENTE: {e(t)}]</span>'

def escribe(rel, texto):
    p = WEB / rel; p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp"); tmp.write_text(texto, encoding="utf-8"); os.replace(tmp, p)

# ---------------- iconos SVG propios ----------------
SW = 'stroke="#16202A" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
ICO = {
 "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3l16 9-16 9z" fill="#fff"/></svg>',
 "caso": f'<svg viewBox="0 0 100 100" aria-hidden="true"><rect x="10" y="18" width="80" height="64" rx="10" fill="#fff" {SW}/><path d="M42 38 L62 50 L42 62 Z" fill="#1F8A4C" {SW}/></svg>',
 "real": f'<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M12 20 Q12 12 20 12 H80 Q88 12 88 20 V58 Q88 66 80 66 H40 L22 84 V66 H20 Q12 66 12 58 Z" fill="#DDF3E5" {SW}/><path d="M30 40 l10 10 l22 -22" fill="none" stroke="#1F8A4C" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 "revisa": f'<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="42" cy="42" r="26" fill="#fff" {SW}/><path d="M61 61 L86 86" {SW}/><path d="M30 42 l8 8 l14 -16" fill="none" stroke="#1F8A4C" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 "regalo": f'<svg viewBox="0 0 100 100" aria-hidden="true"><rect x="16" y="40" width="68" height="48" rx="6" fill="#FFC531" {SW}/><rect x="10" y="28" width="80" height="16" rx="5" fill="#FFC531" {SW}/><path d="M50 28 V88" stroke="#1F8A4C" stroke-width="10"/><path d="M50 28 Q34 8 26 20 Q22 30 50 28 Q66 8 74 20 Q78 30 50 28" fill="#5FD08E" {SW}/></svg>',
 "regalo_b": f'<svg viewBox="0 0 100 100" aria-hidden="true"><rect x="16" y="40" width="68" height="48" rx="6" fill="#fff" {SW}/><rect x="10" y="28" width="80" height="16" rx="5" fill="#fff" {SW}/><path d="M50 28 V88" stroke="#1F8A4C" stroke-width="10"/><path d="M50 28 Q34 8 26 20 Q22 30 50 28 Q66 8 74 20 Q78 30 50 28" fill="#5FD08E" {SW}/></svg>',
}
LOGO = '<img src="/img/logo.svg" width="128" height="100" alt="">'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#fff"/><path d="M6.5 12.5l3.6 3.6 7.4-8" fill="none" stroke="#1F8A4C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FLECHA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V6M5.5 12 12 5.5 18.5 12" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CARRETERA = '<div class="carretera" aria-hidden="true"></div>'

def semaforo(n):
    """Semáforo propio (SVG): nivel 1 verde, 2 ámbar, 3 rojo."""
    luces = [("#C93C3C", n == 3), ("#FFC531", n == 2), ("#1F8A4C", n == 1)]
    nombre = {1: "verde", 2: "ámbar", 3: "rojo"}[n]
    s = f'<svg class="senal" viewBox="0 0 40 92" role="img" aria-label="Semáforo en {nombre}"><rect x="3" y="3" width="34" height="86" rx="10" fill="#16202A"/>'
    for i, (col, on) in enumerate(luces):
        s += f'<circle cx="20" cy="{18 + i * 28}" r="10" fill="{col if on else "#4A5560"}"' + (' stroke="#fff" stroke-width="2"' if on else ' opacity=".55"') + '/>'
    return s + "</svg>"

ROMBO = ('<svg class="senal" viewBox="0 0 60 60" role="img" aria-label="Señal de precaución: nivel para iniciados">'
         '<path d="M30 3 57 30 30 57 3 30Z" fill="#FFC531" stroke="#16202A" stroke-width="4" stroke-linejoin="round"/>'
         '<path d="M30 17v17" stroke="#16202A" stroke-width="5" stroke-linecap="round"/><circle cx="30" cy="42" r="3.2" fill="#16202A"/></svg>')


# ---------------- plantilla común ----------------
def pagina(ruta, titulo, desc, cuerpo, og_img="/img/presentacion-og.jpg", jsonld=None, tipo="website", indexar=True):
    canon = SITIO + ruta
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    robots = '<meta name="robots" content="max-image-preview:large">' if indexar else '<meta name="robots" content="noindex">'
    return f"""<!doctype html>
<html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">{robots}
{f'<link rel="canonical" href="{canon}">' if indexar else ''}
<meta property="og:type" content="{tipo}"><meta property="og:site_name" content="IA en Prácticas"><meta property="og:locale" content="es_ES">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITIO}{og_img}"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="720">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(titulo)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITIO}{og_img}">
<meta name="theme-color" content="#1F8A4C">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=Caveat:wght@700&family=Inter:wght@400;600&display=swap">
<link rel="stylesheet" href="/css/estilo.css?v={VER}">{ld}
<script>document.documentElement.className+=' js'</script>
</head><body>
<a class="salto" href="#contenido">Saltar al contenido</a>
<section class="cookies" id="cookies" role="region" aria-labelledby="cookiesTit" hidden><p class="cookies-tit" id="cookiesTit">¿Nos dejas contar las visitas?</p><p class="cookies-txt">Si aceptas, usamos Google Analytics para saber cuánta gente visita la web, de forma agregada. Sin publicidad ni perfiles. Si rechazas, no se carga nada. <a href="/cookies.html">Política de cookies</a></p><div class="cookies-btns"><button type="button" class="cookies-btn" data-cookies="aceptar">Aceptar</button><button type="button" class="cookies-btn" data-cookies="rechazar">Rechazar</button></div></section>
<header class="cab"><div class="cont">
<a class="marca" href="/" aria-label="IA en Prácticas, inicio">{LOGO}<span>IA en Prácticas</span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu" aria-label="Abrir menú"><span></span><span></span><span></span></button>
<nav class="nav" id="menu" aria-label="Principal">{menu(ruta)}<a class="btn btn-s btn-peq" href="{sus('menu')}" rel="noopener">Newsletter</a></nav>
</div></header>
<main id="contenido">{cuerpo}</main>
<footer class="pie"><div class="cont">
<nav aria-label="Legal y enlaces"><a href="/">Inicio</a><a href="/niveles.html">Niveles</a>{'<a href="/casos/">Casos</a><a href="/conectores/">Conectores</a><a href="/cortos/">Cortos</a>' if _SEC else ''}<a href="/sobre.html">Quiénes somos</a><a href="{D['youtube']}" rel="noopener">YouTube</a><a href="https://www.tiktok.com/@iaenpracticas" rel="noopener">TikTok</a><a href="{sus('pie')}" rel="noopener">Newsletter</a>{'<a href="/datos-que-no-pegar-en-una-ia/">Datos que no pegar en una IA</a>' if GUIA_PUBLICA else ''}<a href="/aviso-legal.html">Aviso legal</a><a href="/privacidad.html">Privacidad</a><a href="/cookies.html">Cookies</a><a class="pref-cookies" href="/cookies.html#preferencias">Preferencias de cookies</a></nav>
<p class="aviso">{AVISO} Las personas y empresas de los casos son ficticias; las respuestas de la IA son reales y se muestran en una interfaz propia (recreación).</p>
<p>© <span class="anio">{date.today().year}</span> IA en Prácticas · IA para principiantes</p>
</div></footer>
<button class="arriba" type="button" aria-label="Volver arriba">{FLECHA}</button>
<script src="/js/web.js?v={VER}" defer></script>
<script src="/js/consentimiento.js?v={VER}" defer></script>
<div class="aviso-modal" id="avisoModal" role="dialog" aria-modal="true" aria-labelledby="avisoTit" hidden><div class="aviso-caja"><button type="button" class="aviso-cerrar" aria-label="Cerrar">×</button><div class="aviso-placa" aria-hidden="true">L</div><h3 id="avisoTit">¡Apuntado en tu cuaderno de prácticas!</h3><p>El <strong id="avisoCaso">caso</strong> está en preparación. ¿Te avisamos cuando salga?</p><p class="muted">Un correo por semana con el caso nuevo y un prompt para copiar. Y de regalo, «Los 10 prompts de supervivencia».</p><a class="btn btn-p" id="avisoBtn" href="{D['newsletter']}" target="_blank" rel="noopener">Sí, avisadme</a> <button type="button" class="btn btn-s aviso-no">Ahora no</button></div></div></body></html>"""

# Biblioteca de prompts y página del Pack (generar_biblioteca.py): en menú y sitemap solo si no son borrador
_leer = lambda f: json.loads((WEB / f).read_text(encoding="utf-8")) if (WEB / f).exists() else {}
_BIB, _PACK = _leer("prompts.json"), _leer("pack.json")
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import guia_datos as _GUIA
    GUIA_PUBLICA = _GUIA.ESTADO != "borrador"
except ImportError:
    _GUIA, GUIA_PUBLICA = None, False
CAJA_GUIA = ('<div class="caja"><h3>Antes de pegar nada</h3><p>Qué datos no conviene pegar nunca en una IA y cómo taparlos en un minuto.</p>'
             '<a class="btn btn-s btn-peq" href="/datos-que-no-pegar-en-una-ia/">Leer la guía</a></div>')
BIBLIOTECA_PUBLICA = bool(_BIB) and _BIB.get("estado") != "borrador"
try:
    import secciones as _SEC   # /casos/, /conectores/, /cortos/ y el corto en cada ficha (regla «todo lo publicado, también en la web»)
except ImportError:
    _SEC = None
PACK_PUBLICO = bool(_PACK) and _PACK.get("estado") != "borrador"

def titulo_seo(c):
    """Título para <title> (≤60 caracteres): titulo_seo del caso y la marca solo si cabe."""
    t = c.get("titulo_seo") or c["titulo"]
    return f"{t} · IA en Prácticas" if len(t) + 18 <= 60 else t

def menu(ruta):
    """Enlaces del menú con el activo marcado (aria-current)."""
    activo = ("casos" if ruta.startswith(("/casos/", "/cortos/")) else "prompts" if ruta.startswith("/prompts/") else "conectores" if ruta.startswith("/conectores/")
              else {"/": "inicio", "/niveles.html": "niveles", "/sobre.html": "sobre"}.get(ruta, ""))
    items = [("inicio", "/", "Inicio"), ("niveles", "/niveles.html", "Niveles"), ("casos", "/casos/" if _SEC else "/#casos", "Casos")]
    if _SEC and _SEC.publicos(): items.append(("conectores", "/conectores/", "Conectores"))
    if BIBLIOTECA_PUBLICA: items.append(("prompts", "/prompts/", "Prompts"))
    items.append(("sobre", "/sobre.html", "Quiénes somos"))
    return "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == activo else ""}>{txt}</a>' for k, h, txt in items)

def video(vid, miniatura, titulo, dur="", ancho=1280, principal=False):
    pend = not vid or vid == "PENDIENTE"
    img = f'<img src="/img/{miniatura}.webp" width="{ancho}" height="{ancho * 9 // 16}" alt="Miniatura del vídeo: {e(titulo)}" ' + ('fetchpriority="high" decoding="async">' if principal else 'loading="lazy" decoding="async">')
    if pend:
        return f'<div class="video pronto" data-video-id="PENDIENTE">{img}<div class="sello" role="status">Muy pronto<small>el vídeo se estrena en breve</small></div></div>'
    return (f'<div class="video" data-video-id="{e(vid)}" data-titulo="{e(titulo)}">{img}'
            f'<button type="button" aria-label="Reproducir: {e(titulo)}{(" (" + dur + ")") if dur else ""}"><span class="play">{ICO["play"]}</span></button>'
            f'<noscript><a href="https://www.youtube.com/watch?v={e(vid)}" style="position:absolute;inset:0" aria-label="Ver en YouTube"></a></noscript></div>')

NIVEL_NOMBRE = {n["n"]: n["nombre"] for n in D["niveles"]}
publicables = [c for c in D["casos"] if c["estado"] == "publicable"]
url_caso = lambda c: f"/casos/{c['slug']}/"

def chips(c):
    amb = c["ambito"]
    s = f'<span class="chip">Nivel {c["nivel"]}</span><span class="chip {"casa" if amb == "casa" else ""}">{"En casa" if amb == "casa" else "En el trabajo"}</span>'
    if c.get("duracion"): s += f'<span class="chip">{e(c["duracion"])} min</span>'
    return s

def tarjeta(c, extra=""):
    if c["estado"] == "publicable":
        img = f'<img src="/img/{c["miniatura"]}-640.webp" width="640" height="360" alt="Miniatura: {e(c["titulo"])}" loading="lazy" decoding="async">'
        cab = f'<div class="examen"><span>Caso {c["n"]}</span><span class="ok">{CHECK}Disponible</span></div>'
        return f'<a class="tarjeta" href="{url_caso(c)}">{cab}{img}<div class="cuerpo"><div class="chips">{chips(c)}</div><h3>{e(c["titulo"])}</h3><p class="muted" style="margin:0">{e(c["aprende"])}</p></div></a>'
    cab = f'<div class="examen"><span>Caso {c["n"]}</span><button type="button" class="casilla avisame" data-caso="{c["n"]}" data-titulo="{e(c["titulo"])}" aria-pressed="false" aria-label="Avísame cuando salga el caso {c["n"]}">Muy pronto</button></div>'
    return f'<div class="tarjeta pronto{(" " + extra) if extra else ""}">{cab}<div class="ph">En preparación</div><div class="cuerpo"><div class="chips">{chips(c)}</div><h3>{e(c["titulo"])}</h3><p class="muted" style="margin:0">{e(c["gag"])}</p></div></div>'

def lista_nivel(n):
    out = []
    for c in D["casos"]:
        if c["nivel"] != n: continue
        t = e(c["titulo"])
        out.append(f'<li><a href="{url_caso(c)}">{t}</a></li>' if c["estado"] == "publicable" else f'<li>{t}</li>')
    return "".join(out)

def bloque_niveles():
    s = '<div class="niveles">'
    for n in D["niveles"]:
        s += f'<div class="nivel n{n["n"]}" id="nivel-{n["n"]}">{semaforo(n["n"])}<div class="num">NIVEL {n["n"]} · CASOS {n["casos"]}</div><h3>{e(n["nombre"])}</h3><p class="muted" style="margin:0">{e(n["desc"])}</p><ol start="{(n["n"] - 1) * 10 + 1}">{lista_nivel(n["n"])}</ol></div>'
    s += f'<div class="nivel trompos" id="iniciados">{ROMBO}<div class="num">NIVEL TROMPOS · PRÓXIMAMENTE</div><h3>Para iniciados</h3><p class="muted">Automatismos completos para quien ya pilota: conectores, recetas guardadas, herramientas extra. Llegará en los próximos meses.</p><p class="nota" style="font-size:1.4rem">¿sin L? sube</p></div></div>'
    return s

def sus(medio, campana=""):
    """Enlace de suscripción con UTM (utm_source=web, como la casilla «Avísame»): permite ver en beehiiv qué bloque trae altas."""
    return f"{D['newsletter']}?utm_source=web&utm_medium={medio}" + (f"&utm_campaign={campana}" if campana else "")

def franja_news(campana, titulo="Un caso nuevo cada semana en tu correo",
                texto="Gratis y sin spam. De regalo, «Los 10 prompts de supervivencia», listos para copiar.", medio="franja"):
    """Franja de suscripción compacta, visible sin bajar hasta el final (noche3, 15/12/2026)."""
    return (f'<div class="franja-news">{ICO["regalo_b"]}<div><b>{e(titulo)}</b><span>{e(texto)}</span></div>'
            f'<a class="btn btn-p btn-peq" href="{sus(medio, campana)}" rel="noopener">Apúntate gratis</a></div>')

NEWS = f"""<section><div class="cont"><div class="news">{ICO['regalo_b']}
<div><h2>Llévate los 10 prompts de supervivencia</h2><p>Apúntate a la newsletter: un caso nuevo cada semana y una chuleta de regalo con los 10 encargos más útiles, listos para copiar. Sin spam: bastante tenemos con los correos que ya escribimos.</p></div>
<a class="btn btn-p" href="{sus('bloque_final')}" rel="noopener">Apúntate gratis</a></div></div></section>"""

# ---------------- portada ----------------
def portada():
    c1 = publicables[0] if publicables else None
    pres = D["presentacion"]
    hero = f"""<section class="hero"><div class="cont"><div>
<span class="etiqueta">IA PARA PRINCIPIANTES</span>
<h1>IA para tu <span class="verde">día a día</span>, sin saber nada de tecnología</h1>
<p class="lead">Casos reales del trabajo y de casa, resueltos con inteligencia artificial paso a paso. Si sabes escribir un mensaje, vas sobrado.</p>
<div class="ctas"><a class="btn btn-p" href="{url_caso(c1) if c1 else '#casos'}">{ICO['play'].replace('fill="#fff"', 'fill="#fff" width="18"')} Ver el primer caso</a>
<a class="btn btn-s" href="{sus('portada')}" rel="noopener">Apúntate y llévate los 10 prompts</a></div></div>
<div class="ilus" role="region" aria-roledescription="carrusel" aria-label="Ejemplos de lo que aprenderás"><div class="chat"><div class="ej activo"><span class="tag-ej">En el trabajo</span><div class="u">Mira mi correo y mi calendario y prepárame la semana.</div><div class="r"><div class="av">IA</div><div style="flex:1"><div class="hecho">✓ 3 reuniones recolocadas, sin choques</div><div class="hecho">✓ 5 correos urgentes, con respuesta en borrador</div><div class="hecho">✓ Plan día a día, con huecos para ti</div></div></div></div><div class="ej"><span class="tag-ej">En el trabajo</span><div class="u">Tengo 200 respuestas de la encuesta de clientes: ¿qué nos dicen y cómo se lo cuento al jefe?</div><div class="r"><div class="av">IA</div><div style="flex:1"><div class="hecho">✓ Las 3 quejas que más se repiten</div><div class="hecho">✓ Tabla y gráficos en Excel</div><div class="hecho">✓ Presentación de 8 diapositivas, lista</div></div></div></div><div class="ej"><span class="tag-ej">En casa</span><div class="u">Organiza el cumpleaños de Lucía: 15 niños, sábado por la tarde, 150 € como mucho.</div><div class="r"><div class="av">IA</div><div style="flex:1"><div class="hecho">✓ Invitación lista para el grupo de padres</div><div class="hecho">✓ Lista de compra con precios: 138 €</div><div class="hecho">✓ Horario de juegos, de 17:00 a 19:30</div></div></div></div><div class="ej-nav" role="tablist" aria-label="Elige un ejemplo"><button type="button" class="ej-dot activo" role="tab" aria-selected="true" aria-label="Ejemplo 1: preparar la semana"></button><button type="button" class="ej-dot" role="tab" aria-selected="false" aria-label="Ejemplo 2: analizar una encuesta"></button><button type="button" class="ej-dot" role="tab" aria-selected="false" aria-label="Ejemplo 3: organizar un cumpleaños"></button><span class="ej-cuenta" aria-live="polite">1 / 3</span></div><div class="ej-barra" aria-hidden="true"><i></i></div></div>
<img class="placa" src="/img/logo.svg" width="128" height="100" alt=""><span class="nota">con la L puesta</span></div>
</div></section>"""
    vid = f"""<section class="sec-alt"><div class="cont duo"><div>{video(pres['youtube_id'], pres['miniatura'], pres['titulo'], pres['duracion'])}</div>
<div><h2>Esto es IA en Prácticas</h2><p>Un canal para quien quiere usar la IA en el trabajo y en casa sin hacerse un máster. Los casos van de menos a más: empiezas con la L puesta y, si ya te manejas, saltas al nivel que te interese.</p>
<p class="muted">Vídeo de presentación · {e(pres['duracion'])} min</p></div></div></section>"""
    niveles = f'<section id="niveles"><div class="cont"><div class="cab-sec"><h2>Elige tu nivel</h2><p class="muted">Treinta casos ordenados de más fácil a menos fácil. Mitad trabajo, mitad casa. ¿Ya te manejas? Sáltate dos o tres y ve a lo gordo.</p></div>{bloque_niveles()}</div></section>'
    proximos = [c for c in D["casos"] if c["estado"] != "publicable"][:7]
    tarjetas = "".join(tarjeta(c) for c in publicables) + "".join(tarjeta(c, "solo-ancho" if i >= 5 else "") for i, c in enumerate(proximos))
    ver = ('<p class="ctas-sec" style="margin-top:26px"><a class="btn btn-p btn-peq" href="/casos/">Ver todos los casos</a> <a class="btn btn-s btn-peq" href="/casos/#empieza">9 casos en 30 minutos</a> '
           '<a class="btn btn-s btn-peq" href="/conectores/">Conectores</a></p>') if _SEC else ""
    casos = f'<section id="casos" class="sec-alt"><div class="cont"><div class="cab-sec"><h2>Casos</h2><p class="muted">Cada vídeo, un caso. Corto, al grano y con la plantilla para que lo hagas tú.</p></div><div class="rejilla">{tarjetas}</div>{ver}</div></section>'
    como = f"""<section><div class="cont"><div class="cab-sec"><h2>Cómo son los vídeos</h2></div><div class="puntos">
<div class="punto">{ICO['caso']}<h3>Un caso, menos de 10 minutos</h3><p>Una tarea de verdad, de principio a fin. Sin teoría que no vayas a usar.</p></div>
<div class="punto">{ICO['real']}<h3>Personajes inventados, respuesta real</h3><p>Marta y su empresa de tornillos no existen. Lo que contesta la IA, sí: se genera de verdad y no se maquilla.</p></div>
<div class="punto">{ICO['revisa']}<h3>La revisamos juntos</h3><p>La IA ayuda, pero quien firma eres tú. Te enseñamos qué mirar antes de darle a enviar.</p></div>
<div class="punto">{ICO['regalo']}<h3>Plantilla gratis</h3><p>Te llevas el prompt listo para copiar. Copiar y pegar también cuenta como aprender.</p></div>
</div><p class="muted" style="margin-top:22px">Aquí nos reímos de las situaciones, nunca de ti.</p></div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "IA en Prácticas", "url": SITIO + "/", "inLanguage": "es",
           "description": "IA para principiantes: casos del día a día en el trabajo y en casa."},
          {"@context": "https://schema.org", "@type": "Organization", "name": "IA en Prácticas", "url": SITIO + "/", "logo": SITIO + "/apple-touch-icon.png",
           "sameAs": [D["youtube"], "https://iaenpracticas.beehiiv.com", "https://www.tiktok.com/@iaenpracticas"]}]
    escribe("index.html", pagina("/", "IA en Prácticas · IA para tu día a día, sin tecnicismos",
                                 "Aprende a usar la inteligencia artificial en tu día a día, en el trabajo y en casa, con casos prácticos cortos y plantillas gratis. Para principiantes.",
                                 hero + vid + CARRETERA + niveles + casos + CARRETERA + como + NEWS, jsonld=ld))

# ---------------- página de caso ----------------
def relacionados(c):
    """Anterior y siguiente caso publicado, más uno del mismo nivel y del otro ámbito (si existe)."""
    i = publicables.index(c); el = []
    if i > 0: el.append(("Caso anterior", publicables[i - 1]))
    if i + 1 < len(publicables): el.append(("Siguiente caso", publicables[i + 1]))
    usados = {x["n"] for _, x in el} | {c["n"]}
    otro = next((x for x in publicables if x["n"] not in usados and x["nivel"] == c["nivel"] and x["ambito"] != c["ambito"]), None)
    if otro: el.append(("En casa" if otro["ambito"] == "casa" else "En el trabajo", otro))
    if not el: return ""
    return ('<section class="relacionados"><h2>Sigue practicando</h2><div class="rejilla">'
            + "".join(f'<a class="tarjeta" href="{url_caso(x)}"><div class="examen"><span>{e(et)}</span><span>Caso {x["n"]}</span></div>'
                      f'<img src="/img/{x["miniatura"]}-640.webp" width="640" height="360" alt="Miniatura: {e(x["titulo"])}" loading="lazy" decoding="async">'
                      f'<div class="cuerpo"><h3>{e(x["titulo"])}</h3><p class="muted" style="margin:0">{e(x["aprende"])}</p></div></a>' for et, x in el)
            + "</div></section>")

def transcripcion(c):
    t = WEB / "_build" / "transcripciones" / f"{c['slug']}.txt"
    if not t.exists(): return ""
    bloques = [b.strip() for b in t.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    return "".join(f"<p>{e(b)}</p>" for b in bloques)

def pag_caso(c):
    url = url_caso(c)
    plantilla = re.sub(r"\[([^\]]+)\]", lambda m: f'<span class="hueco">[{e(m.group(1))}]</span>', e(c["plantilla"]))
    faq = c.get("faq", [])
    trans = transcripcion(c)
    cuerpo = f"""<div class="cont"><nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li><a href="/casos/">Casos</a></li><li><a href="/niveles.html#nivel-{c['nivel']}">Nivel {c['nivel']}</a></li><li aria-current="page">Caso {c['n']}</li></ol></nav>
<header class="caso-cab"><div class="chips" style="margin-bottom:12px">{chips(c)}</div><h1>{e(c['titulo'])}</h1><p class="lead muted" style="font-size:1.15rem;max-width:40em">{e(c['descripcion'])}</p></header>
<div class="dos-col"><div>
{video(c['youtube_id'], c['miniatura'], c['titulo'], c.get('duracion', ''), principal=True)}
{franja_news(f"caso-{c['n']}")}
<h2 style="margin-top:40px">De qué va</h2><p>{e(c['resumen'])}</p>
<h2>Paso a paso</h2><div class="caja"><ol class="pasos">{"".join(f"<li><span>{e(p)}</span></li>" for p in c.get('pasos', []))}</ol></div>
<h2>El prompt del vídeo</h2><div class="prompt" id="prompt-video">{e(c['prompt'])}</div><button class="btn btn-s btn-peq copiar" type="button" data-copiar="prompt-video" hidden>Copiar el prompt</button>
<h2 style="margin-top:36px">Preguntas frecuentes</h2>{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)}
{f'<h2 style="margin-top:36px">Transcripción del vídeo</h2><details class="trans"><summary>Leer la transcripción completa</summary>{trans}</details>' if trans else ''}
</div><aside>
<div class="caja"><h3>Tu plantilla</h3><div class="prompt" id="prompt-plantilla">{plantilla}</div><button class="btn btn-s btn-peq copiar" type="button" data-copiar="prompt-plantilla" hidden>Copiar la plantilla</button></div>
{f'''<div class="caja"><h3>Descargable gratis</h3><p>«{e(c['descargable']['titulo'])}»: {e(c['descargable'].get('texto', 'la guía con la plantilla, ejemplos y qué revisar antes de enviar.'))}</p><a class="btn btn-p btn-peq" href="/{c['descargable']['pdf']}" download>Descargar PDF</a></div>''' if c.get('descargable') else ''}
{_SEC.caja_corto(sys.modules[__name__], c) if _SEC else ''}{CAJA_GUIA if GUIA_PUBLICA and c['n'] in (3, 9, 10) else ''}<div class="caja"><h3>¿Te ha servido?</h3><p>Cada semana, un caso nuevo en tu correo.</p><a class="btn btn-s btn-peq" href="{sus('caja_lateral', f"caso-{c['n']}")}" rel="noopener">Apúntate</a></div>
</aside></div>{relacionados(c)}</div>{CARRETERA}{NEWS}"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITIO + "/"},
              {"@type": "ListItem", "position": 2, "name": "Casos", "item": SITIO + "/casos/"},
              {"@type": "ListItem", "position": 3, "name": c["titulo"], "item": SITIO + url}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    vid = c.get("youtube_id")
    if vid and vid != "PENDIENTE":   # VideoObject solo con vídeo real (si no, Search Console da error)
        m, s = (c.get("duracion") or "0:0").split(":")
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": c["titulo"], "description": c["descripcion"],
                   "thumbnailUrl": [SITIO + f"/img/{c['miniatura']}-og.jpg"], "uploadDate": c["fecha"], "duration": f"PT{int(m)}M{int(s)}S",
                   "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/watch?v={vid}", "inLanguage": "es"})
    escribe(f"casos/{c['slug']}/index.html", pagina(url, titulo_seo(c), c.get("desc_seo") or c["descripcion"], cuerpo,
                                                   og_img=f"/img/{c['miniatura']}-og.jpg", jsonld=ld, tipo="article"))

# ---------------- páginas simples ----------------
def simple(ruta, fichero, titulo, desc, h1, contenido, indexar=True):
    escribe(fichero, pagina(ruta, titulo, desc, f'<div class="cont legal"><h1>{h1}</h1>{contenido}</div>', indexar=indexar))

def simples():
    ld_niv = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Casos de IA en Prácticas", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "url": SITIO + url_caso(c), "name": c["titulo"]} for k, c in enumerate(publicables)]}]
    escribe("niveles.html", pagina("/niveles.html", "Niveles y temario · IA en Prácticas",
        "Los 30 casos de IA en Prácticas ordenados por nivel: de la L recién puesta a rumbo al carné. Elige por dónde empezar.",
        f'<section><div class="cont"><div class="cab-sec"><h1>Elige tu nivel</h1><p class="lead muted">Treinta casos, de menos a más. Cada uno un poco más completo, pero siempre para aprendices. Si ya no necesitas la L, sube de nivel.</p></div>{bloque_niveles()}</div></section>{NEWS}', jsonld=ld_niv))
    simple("/sobre.html", "sobre.html", "Quiénes somos · IA en Prácticas", "Qué es IA en Prácticas, para quién es y cómo hacemos los vídeos.", "Quiénes somos", f"""
<p>IA en Prácticas es un canal de YouTube, una newsletter y una pequeña colección de plantillas para aprender a usar la inteligencia artificial <b>en el día a día</b>: en el trabajo y en casa, sin saber nada de tecnología.</p>
<h2>Para quién es</h2><p>Para quien nunca ha usado la IA, o la usa poco y le da respeto. Normal. Aquí todos llevamos la L puesta.</p>
<h2>Cómo lo hacemos</h2><p>Cada vídeo es un caso con personas y empresas inventadas. Las respuestas de la IA, en cambio, son reales: se generan el día de la grabación y se muestran en una interfaz propia (recreación), con el modelo y la fecha en pantalla. Las revisamos juntos y te dejamos la plantilla para que lo hagas tú.</p>
<p>Usamos sobre todo Claude porque es el asistente con el que trabajamos a diario, pero lo que enseñamos sirve con cualquier asistente parecido.</p>
<h2>Independencia</h2><p>{AVISO}</p><p>La locución de los vídeos es sintética (voces generadas por ordenador) y así se indica en YouTube.</p>""")
    simple("/aviso-legal.html", "aviso-legal.html", "Aviso legal · IA en Prácticas", "Aviso legal del sitio web iaenpracticas.com.", "Aviso legal", f"""
<p>En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), se informa:</p>
<h2>Titular</h2><p>Titular del sitio: <b>{TITULAR}</b>.<br>Correo de contacto: <a href="mailto:iaenpracticas@gmail.com">iaenpracticas@gmail.com</a></p>
<h2>Objeto</h2><p>Este sitio ofrece contenidos divulgativos y plantillas gratuitas sobre el uso de herramientas de inteligencia artificial en tareas cotidianas.</p>
<h2>Propiedad intelectual</h2><p>Los textos, gráficos, logotipos, plantillas y vídeos propios de IA en Prácticas pertenecen a su titular. Puedes usar las plantillas para tu uso personal o profesional; no está permitido redistribuirlas como propias ni venderlas.</p>
<h2>Marcas de terceros</h2><p>{AVISO} Las menciones a productos de terceros son descriptivas.</p>
<h2>Responsabilidad</h2><p>Los contenidos tienen carácter informativo. Las respuestas de la IA mostradas son ejemplos reales de una fecha concreta y pueden variar. Revisa siempre lo que te devuelva una IA antes de usarlo.</p>
<h2>Enlaces</h2><p>El sitio enlaza a YouTube y a beehiiv. No somos responsables de sus contenidos ni de sus políticas.</p>""")
    simple("/privacidad.html", "privacidad.html", "Política de privacidad · IA en Prácticas", "Cómo tratamos tus datos en iaenpracticas.com (RGPD).", "Política de privacidad", f"""
<p>Esta web es informativa: no tiene formularios propios ni publicidad. Solo si lo aceptas en el aviso de cookies, mide las visitas con Google Analytics (ver abajo).</p>
<h2>Responsable</h2><p><b>{TITULAR}</b> · contacto: <a href="mailto:iaenpracticas@gmail.com">iaenpracticas@gmail.com</a>.</p>
<h2>Newsletter</h2><p>La suscripción se hace en <a href="{D['newsletter']}" rel="noopener">beehiiv</a>, que actúa como encargado del tratamiento. Al suscribirte, beehiiv trata tu correo electrónico para enviarte la newsletter. Base jurídica: tu consentimiento (art. 6.1.a RGPD), que puedes retirar en cualquier momento con el enlace «darse de baja» de cada correo. Los datos se conservan mientras sigas suscrito. beehiiv puede tratar datos fuera del Espacio Económico Europeo con las garantías previstas en el RGPD; consulta su política de privacidad.</p>
<h2>Medición de visitas (Google Analytics 4)</h2><p><b>Qué es y para qué:</b> Google Analytics 4 es un servicio de Google que usamos únicamente para medir las visitas de forma agregada (cuántas personas entran, qué páginas leen, desde qué tipo de dispositivo y de dónde llegan) y así mejorar los contenidos. No lo usamos para publicidad ni para hacer perfiles: las señales de Google y la personalización de anuncios están desactivadas.</p>
<p><b>Datos que se tratan:</b> identificadores en línea guardados en las cookies <code>_ga</code> y <code>_ga_{GA_ID.split("-", 1)[1]}</code>, páginas visitadas, fecha y hora, tipo de navegador y dispositivo, y ubicación aproximada (país o ciudad). Google Analytics 4 no registra ni guarda las direcciones IP.</p>
<p><b>Base jurídica:</b> tu consentimiento (art. 6.1.a RGPD y art. 22.2 LSSI-CE). Sin tu «Aceptar», Analytics no se carga ni se envía nada a Google.</p>
<p><b>Proveedor:</b> Google Ireland Limited (Gordon House, Barrow Street, Dublín 4, Irlanda), que actúa como encargado del tratamiento. Los datos pueden transferirse a Google LLC, en Estados Unidos, con las garantías del Marco de Privacidad de Datos UE-EE. UU. y las cláusulas contractuales tipo de la Comisión Europea.</p>
<p><b>Conservación:</b> los datos de eventos se conservan en Google Analytics un máximo de 14 meses; las cookies duran lo indicado en la <a href="/cookies.html">política de cookies</a>.</p>
<p><b>Retirar el consentimiento:</b> en cualquier momento, desde «Preferencias de cookies», al pie de todas las páginas. Si lo retiras, se borran las cookies de Analytics y deja de cargarse.</p>
<h2>Vídeos de YouTube</h2><p>Los vídeos se muestran con el modo de privacidad mejorada (youtube-nocookie.com) y <b>solo se cargan si pulsas el botón de reproducir</b>. Hasta entonces, YouTube no recibe ningún dato de tu visita. Al reproducirlos, se aplica la política de privacidad de Google.</p>
<h2>Tus derechos</h2><p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a <a href="mailto:iaenpracticas@gmail.com">iaenpracticas@gmail.com</a>. Si crees que no se han respetado, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>
<p class="muted">Última actualización: 15/12/2026.</p>""")
    simple("/cookies.html", "cookies.html", "Política de cookies · IA en Prácticas", "Qué cookies usa iaenpracticas.com: solo las de Google Analytics, y solo si las aceptas. Cómo cambiar tu elección.", "Política de cookies", f"""
<p>Una cookie es un pequeño archivo que una web guarda en tu navegador. Esta web <b>no usa cookies propias ni publicidad</b>. Solo usa las cookies de <b>Google Analytics 4</b>, y solo si las aceptas en el aviso que aparece la primera vez.</p>
<h2 id="preferencias">Tu elección</h2><p>Puedes aceptar o rechazar, y cambiar de opinión cuando quieras con «Preferencias de cookies», al pie de todas las páginas.</p>
<p><a class="btn btn-s btn-peq pref-cookies" href="#preferencias">Cambiar mis preferencias</a></p>
<p>Si rechazas, no se carga nada de Google Analytics y no volvemos a preguntarte hasta dentro de 6 meses. Si antes habías aceptado y ahora rechazas, se borran las cookies de Analytics.</p>
<h2>Cookies de análisis (solo si aceptas)</h2>
<div class="tabla-cookies"><table><thead><tr><th>Cookie</th><th>Proveedor</th><th>Para qué</th><th>Duración</th></tr></thead><tbody>
<tr><td><code>_ga</code></td><td>Google Ireland Limited</td><td>Distinguir visitantes de forma anónima para contar visitas</td><td>2 años</td></tr>
<tr><td><code>_ga_{GA_ID.split("-", 1)[1]}</code></td><td>Google Ireland Limited</td><td>Mantener el estado de la sesión de Google Analytics 4</td><td>2 años</td></tr>
</tbody></table></div>
<p><b>Finalidad:</b> medir las visitas de forma agregada para saber qué contenidos se leen y mejorarlos. Las señales de Google y la personalización de anuncios están desactivadas, y los permisos de publicidad del modo de consentimiento de Google quedan siempre denegados.</p>
<p><b>Base jurídica:</b> tu consentimiento (art. 22.2 LSSI-CE y art. 6.1.a RGPD).</p>
<p><b>Transferencias internacionales:</b> Google puede tratar los datos en Estados Unidos (Google LLC), con las garantías del Marco de Privacidad de Datos UE-EE. UU. y las cláusulas contractuales tipo. Más información en la política de privacidad de Google (policies.google.com/privacy).</p>
<h2>Lo que guarda la propia web</h2><p>Para recordar tu elección guardamos en tu navegador (almacenamiento local, no es una cookie) un dato con «aceptar» o «rechazar» y la fecha. Caduca a los 6 meses. No se envía a ningún sitio.</p>
<h2>Vídeos de YouTube</h2><p>Los vídeos se cargan con el modo de privacidad mejorada (youtube-nocookie.com) y solo cuando pulsas «reproducir». Antes de ese clic, solo ves una imagen alojada en esta web. Al reproducir, YouTube (Google) puede usar almacenamiento local o cookies según su propia política.</p>
<h2>Fuentes tipográficas</h2><p>Las fuentes se cargan desde Google Fonts, que no instala cookies pero recibe la dirección IP para servir los archivos.</p>
<h2>Newsletter</h2><p>Al pulsar «Apúntate» sales a beehiiv, que tiene su propia política de cookies.</p>
<h2>Cómo borrarlas desde el navegador</h2><p>También puedes borrar o bloquear las cookies desde la configuración de tu navegador (Chrome, Firefox, Safari, Edge…), en el apartado de privacidad.</p>
<p class="muted">Última actualización: 15/12/2026.</p>""")
    escribe("404.html", pagina("/404.html", "Página no encontrada · IA en Prácticas", "Esta página no existe.",
        f'<section class="hero"><div class="cont"><div><span class="etiqueta">ERROR 404</span><h1>Esta página se ha <span class="verde">calado</span></h1><p class="lead">Pasa hasta con la L puesta. Vuelve al inicio y elige un caso.</p><div class="ctas"><a class="btn btn-p" href="/">Ir al inicio</a><a class="btn btn-s" href="/niveles.html">Ver los niveles</a></div></div></div></section>', indexar=False))

def tecnicos():
    # lastmod real: fecha del caso; portada y niveles, la del último caso; el resto, la de su texto (no la de cada regeneración)
    ultimo = max([c.get("fecha") or LEGAL_FECHA for c in publicables] + [LEGAL_FECHA])
    urls = [("/", ultimo), ("/niveles.html", ultimo), ("/sobre.html", LEGAL_FECHA)] + [(url_caso(c), c.get("fecha") or ultimo) for c in publicables]
    if BIBLIOTECA_PUBLICA:
        fb = _BIB.get("fecha") or ultimo
        urls += [(u, fb) for u in ["/prompts/", "/prompts/casa/", "/prompts/trabajo/", "/prompts/conectores/"] + [f"/prompts/conectores/{c['id']}/" for c in _BIB["conectores"]] + [f"/prompts/{p['slug']}/" for p in _BIB["prompts"]]]
    if PACK_PUBLICO: urls.append(("/pack/", _PACK.get("fecha") or ultimo))
    if GUIA_PUBLICA: urls.append((_GUIA.RUTA, _GUIA.FECHA))
    if _SEC: urls += _SEC.urls(sys.modules[__name__], ultimo)
    urls += [("/aviso-legal.html", LEGAL_FECHA), ("/privacidad.html", COOKIES_FECHA), ("/cookies.html", COOKIES_FECHA)]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITIO}{u}</loc><lastmod>{f}</lastmod></url>\n" for u, f in urls) + "</urlset>\n"
    escribe("sitemap.xml", sm)
    escribe("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /_build/\nDisallow: /_capturas/\n\nSitemap: {SITIO}/sitemap.xml\n")
    escribe("CNAME", "iaenpracticas.com\n")
    escribe(".nojekyll", "")

if __name__ == "__main__":
    portada(); simples()
    for c in publicables: pag_caso(c)
    if _GUIA: _GUIA.construir(sys.modules[__name__])
    if _SEC: _SEC.construir(sys.modules[__name__])   # guía «datos que no pegar» (en sitemap y pie solo si es publicable)
    tecnicos()
    print("web generada:", len(publicables), "caso(s) publicable(s) ·", sum(1 for _ in WEB.rglob("*.html")), "páginas HTML")
