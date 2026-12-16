# -*- coding: utf-8 -*-
"""Secciones que reflejan en la web todo lo publicado en redes (regla de Dani, 15/12/2026):
  /casos/                 índice de casos + recopilatorio «Empieza por aquí: 9 casos en 30 minutos»
  /conectores/            índice de la serie Conectores
  /conectores/<id>/       una ficha por conector (vídeo, para qué sirve, cómo se conecta, límites, prompts, descargable, recomendación)
  /cortos/                Shorts ya publicados, generados desde produccion/cortos/cola_shorts.json (sin tocar a mano)
  + caja «Su corto» en cada ficha de caso (caja_corto).
Lo llama generar.py (construir y urls). Solo usa datos de vídeos ya públicos. Carga diferida: ningún reproductor hasta el clic."""
import csv, json, re, subprocess
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
RAIZ = WEB.parent
FFMPEG = r"C:\ProgramData\chocolatey\bin\ffmpeg.exe"
_j = lambda p: json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
B = _j(WEB / "prompts.json")
CON = B.get("conectores", [])
AF = {p["id"]: p for p in _j(RAIZ / "ingresos" / "afiliados.json").get("programas", [])}
REL = _j(RAIZ / "produccion" / "relaciones_videos.json")
COLA = _j(RAIZ / "produccion" / "cortos" / "cola_shorts.json").get("cola", [])
CORTOS_META = {c["archivo"]: c for c in _j(RAIZ / "produccion" / "cortos" / "cortos.json").get("cortos", [])}
DUR = _j(WEB / "_build" / "duraciones.json").get("videos", {})
# Meta descriptions escritas a mano (≤155 caracteres, sin cortar), resumen de la descripción ya publicada en YouTube.
DESC_SEO = {
    "gmail": "Conecta Gmail a la IA paso a paso y ponle límites: que lea y resuma, pero que no envíe nada por su cuenta. Tres usos y prompts para copiar.",
    "calendar": "Conecta Google Calendar a la IA paso a paso: que mire y proponga, pero que no borre. Choques de la semana y más, con prompts para copiar.",
    "drive": "Conecta Google Drive a la IA paso a paso y con los permisos justos: encuentra documentos y pregunta a varios a la vez. Con prompts para copiar.",
    "canva": "Conecta Canva a la IA paso a paso: crear sí, editar preguntando. Un cartel desde cero y dos usos más, con prompts listos para copiar.",
    "monday": "Conecta monday.com a la IA paso a paso: leer y proponer sí; crear o cambiar tareas, preguntando antes. Tres usos y prompts para copiar.",
    "microsoft-365": "Conecta Microsoft 365 a la IA paso a paso: Outlook, Teams y OneDrive a la vez. Leer sí; enviar o crear, preguntando. Prompts para copiar.",
    "notion": "Conecta Notion a la IA paso a paso: pregunta a tu wiki y a tus tablas. Leer sí; crear o editar páginas, preguntando. Prompts para copiar.",
    "slack": "Conecta Slack a la IA paso a paso: decisiones de un canal, hilos resumidos y avisos. Leer sí; enviar, preguntando. Prompts para copiar.",
}
SLUG = {"gmail": "gmail", "calendar": "google-calendar", "drive": "google-drive", "canva": "canva", "monday": "monday", "microsoft-365": "microsoft-365", "notion": "notion", "slack": "slack"}
GUION = {1: "con01_gmail_guion.md", 2: "con02_calendar_guion.md", 3: "con03_drive_guion.md", 4: "con04_canva_guion.md", 5: "con05_monday_guion.md", 6: "con06_microsoft365_guion.md", 7: "con07_notion_guion.md", 8: "con08_slack_guion.md"}

def _subidas():
    f = RAIZ / "produccion" / "subidas.csv"
    if not f.exists(): return {}
    with open(f, encoding="utf-8") as h:
        return {r["video_id"]: r["fecha"][:10] for r in csv.DictReader(h)}
SUBIDAS = _subidas()

def _meta(n):
    m = _j(RAIZ / "herramientas" / "youtube" / f"meta_con0{n}.json")
    return m.get("titulo", ""), (m.get("descripcion", "").split("\n\n")[0] if m else "")

def _ficha(n):
    """Lee la sección «Descargable · Ficha del conector» del guion: Qué hace, Cómo se conecta, Permisos recomendados, Seguridad."""
    p = RAIZ / "guiones" / "conectores" / GUION[n]
    if not p.exists(): return {}
    t = p.read_text(encoding="utf-8")
    i = t.find("## Descargable · Ficha del conector")
    if i < 0: return {}
    sec = t[i: t.find("\n---", i)]
    out = {}
    for m in re.finditer(r"^- \*\*(.+?):\*\*\s*(.*)$", sec, re.M):
        v = re.sub(r"\s*\[VERIFICAR[^\]]*\]", "", m.group(2)).strip().rstrip(".")
        out[m.group(1).strip()] = v
    return out

def url_con(c): return f"/conectores/{SLUG.get(c['id'], c['id'])}/"
def publicos(): return [c for c in CON if c.get("video_publico") and c.get("youtube_id")]
def cortos_publicados(): return [x for x in COLA if x.get("estado") == "subido" and x.get("video_id")]

def _iso(d):   # "3:06" -> PT3M6S
    m, s = (d or "0:0").split(":"); return f"PT{int(m)}M{int(s)}S"

def video_obj(G, vid, nombre, desc, mini, dur, fecha):
    o = {"@context": "https://schema.org", "@type": "VideoObject", "name": nombre, "description": desc or nombre,
         "thumbnailUrl": [G.SITIO + mini], "uploadDate": fecha or G.HOY, "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}",
         "contentUrl": f"https://www.youtube.com/watch?v={vid}", "inLanguage": "es"}
    if dur: o["duration"] = _iso(dur)
    return o

def caja_recomendacion(G, c):
    """Caja del enlace de recomendación (mismo texto que la biblioteca): solo si el programa está activo y tiene enlace."""
    pid = c.get("afiliado")
    if not pid or pid not in AF or not AF[pid].get("enlace") or "activo" not in AF[pid].get("estado", ""): return ""
    cj = c.get("afiliado_caja") or {"titulo": "¿Aún sin correo de empresa?",
                                    "texto": f'Los conectores de {c["nombre"]} funcionan igual con una cuenta de Google Workspace (correo con tu dominio, Drive y Calendar de empresa).',
                                    "boton": "Ver Google Workspace"}
    e = G.e
    return (f'<div class="caja recomendacion"><h3>{e(cj["titulo"])}</h3><p>{e(cj["texto"])}</p>'
            f'<a class="btn btn-p btn-peq" href="{e(AF[pid]["enlace"])}" rel="sponsored noopener" target="_blank">{e(cj["boton"])}</a>'
            f'<p class="muted peq">Enlace de recomendación: si contratas desde él, el canal puede recibir una comisión. A ti no te cuesta más.</p></div>')

# ---------------- cortos ----------------
def miniatura_corto(x):
    """Fotograma propio del Short (vertical, 360x640) para la fachada: se extrae una vez con ffmpeg; si falla, se usa la del caso."""
    nombre = "corto-" + x["archivo"].rsplit(".", 1)[0]
    dst = WEB / "img" / f"{nombre}.webp"
    if not dst.exists():
        src = RAIZ / "produccion" / "cortos" / x["archivo"]
        try:
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "1.2", "-i", str(src), "-frames:v", "1", "-vf", "scale=360:640:force_original_aspect_ratio=increase,crop=360:640",
                            "-c:v", "libwebp", "-quality", "82", str(dst)], capture_output=True, timeout=60, creationflags=0x08000000)
        except Exception:
            pass
    return f"/img/{nombre}.webp" if dst.exists() else None

def corto_html(G, x, caso=None, titulo_caso=True):
    e = G.e
    meta = CORTOS_META.get(x["archivo"], {})
    tit = meta.get("titulo") or f"Corto del caso {x.get('caso')}"
    mini = miniatura_corto(x) or (f"/img/{caso['miniatura']}-640.webp" if caso else "/img/presentacion-640.webp")
    dur = f"{int(round(meta['duracion_s']))} s" if meta.get("duracion_s") else ""
    pie = ""
    if caso and titulo_caso:
        pie = f'<p class="muted peq" style="margin:8px 0 0">Caso {caso["n"]} · <a href="/casos/{caso["slug"]}/">{e(caso["titulo"])}</a></p>'
    elif x.get("conector") and titulo_caso:   # cortos de la serie Conectores: enlazan a la ficha del conector
        k = next((c for c in CON if c.get("n") == x["conector"]), None)
        if k: pie = f'<p class="muted peq" style="margin:8px 0 0">Conectores {k["n"]} · <a href="{url_con(k)}">{e(k["nombre"])}</a></p>'
    return (f'<figure class="corto"><div class="video vertical" data-video-id="{e(x["video_id"])}" data-titulo="{e(tit)}">'
            f'<img src="{mini}" width="360" height="640" alt="Fotograma del corto: {e(tit)}" loading="lazy" decoding="async">'
            f'<button type="button" aria-label="Reproducir el corto: {e(tit)}{(" (" + dur + ")") if dur else ""}"><span class="play">{G.ICO["play"]}</span></button>'
            f'<noscript><a href="https://www.youtube.com/shorts/{e(x["video_id"])}" style="position:absolute;inset:0" aria-label="Ver en YouTube"></a></noscript></div>'
            f'<figcaption><b>{e(tit)}</b>{(" · " + dur) if dur else ""}{pie}</figcaption></figure>')

def caja_corto_con(G, c):
    """Para la ficha de un conector: su(s) corto(s) ya publicado(s)."""
    xs = [x for x in cortos_publicados() if x.get("conector") == c.get("n")]
    if not xs: return ""
    return ('<div class="caja"><h3>Su corto</h3>' + "".join(corto_html(G, x, None, titulo_caso=False) for x in xs)
            + '<p class="muted peq" style="margin:10px 0 0">Todos los cortos en <a href="/cortos/">Cortos</a>.</p></div>')

def caja_corto(G, c):
    """Para la ficha de caso: su(s) corto(s) ya publicado(s)."""
    xs = [x for x in cortos_publicados() if x.get("caso") == c["n"]]
    if not xs: return ""
    return ('<div class="caja"><h3>Su corto</h3>' + "".join(corto_html(G, x, c, titulo_caso=False) for x in xs)
            + '<p class="muted peq" style="margin:10px 0 0">Todos los cortos en <a href="/cortos/">Cortos</a>.</p></div>')

def pag_cortos(G):
    e = G.e
    casos = {c["n"]: c for c in G.D["casos"]}
    xs = cortos_publicados()
    rej = "".join(corto_html(G, x, casos.get(x.get("caso"))) for x in reversed(xs)) or '<p class="muted">Muy pronto, el primer corto.</p>'
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Cortos de IA en Prácticas", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "item": video_obj(G, x["video_id"], CORTOS_META.get(x["archivo"], {}).get("titulo", "Corto"),
          (CORTOS_META.get(x["archivo"], {}).get("descripciones", {}).get("youtube_shorts", "") or "").split("\n")[0],
          (miniatura_corto(x) or "/img/presentacion-640.webp"), "", (x.get("fecha") or "")[:10])} for k, x in enumerate(reversed(xs))]}]
    cuerpo = (f'<section><div class="cont"><nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li><a href="/casos/">Casos</a></li><li aria-current="page">Cortos</li></ol></nav>'
              f'<div class="cab-sec"><h1>Cortos</h1><p class="lead muted">Un minuto, una idea: los trucos de cada caso en vertical. El vídeo solo se carga cuando le das a reproducir. '
              f'¿Te sabe a poco? Cada corto lleva a su caso completo, con la plantilla gratis.</p></div>'
              f'{G.franja_news("cortos", titulo="¿Te sabe a poco un minuto?", texto="Cada semana, un caso completo en tu correo, con el prompt y la plantilla. Gratis y con «Los 10 prompts de supervivencia» de regalo.")}'
              f'<div class="rejilla-cortos">{rej}</div>'
              f'<p class="muted" style="margin-top:24px">También en <a href="{G.D["youtube"]}/shorts" rel="noopener">YouTube</a> y <a href="https://www.tiktok.com/@iaenpracticas" rel="noopener">TikTok</a>.</p></div></section>'
              f'{G.CARRETERA}{G.NEWS}')
    G.escribe("cortos/index.html", G.pagina("/cortos/", "Cortos: trucos de IA en un minuto · IA en Prácticas",
              "Los cortos de IA en Prácticas: un truco de IA para el día a día en menos de un minuto, cada uno con su caso completo y la plantilla gratis.",
              cuerpo, jsonld=ld))

# ---------------- casos (índice + recopilatorio) ----------------
def bloque_recopilatorio(G):
    r = REL.get("recopilatorio") or {}
    vid = r.get("youtube_id")
    if not vid: return ""
    e = G.e
    casos = {f"caso{c['n']:02d}": c for c in G.D["casos"]}
    caps = []
    for k in r.get("capitulos", []):
        c = casos.get(k.get("caso"))
        t = f"https://www.youtube.com/watch?v={vid}&t={sum(int(a) * b for a, b in zip(k['inicio'].split(':')[::-1], (1, 60, 3600)))}s"
        nombre = f"Caso {c['n']} · {e(c['titulo'])}" if c else e(k.get("titulo", ""))
        enlace = f'<a href="/casos/{c["slug"]}/">{nombre}</a>' if c and c["estado"] == "publicable" else nombre
        caps.append(f'<li><a class="cap-t" href="{t}" rel="noopener" aria-label="Ver desde el minuto {e(k["inicio"])} en YouTube">{e(k["inicio"])}</a> {enlace}</li>')
    dur = DUR.get(vid, "30:04")
    return (f'<section class="recop" id="empieza"><div class="cont"><div class="recop-caja"><div class="duo">'
            f'<div>{G.video(vid, "recopilatorio", r.get("titulo", "Recopilatorio"), dur)}</div>'
            f'<div><span class="etiqueta">EMPIEZA POR AQUÍ</span><h2>9 casos en 30 minutos</h2>'
            f'<p>Los casos del nivel 1 seguidos y en orden: correos difíciles, resúmenes y reuniones en el trabajo; cenas, compras, vecinos y la factura de la luz en casa. '
            f'Cada capítulo te lleva a su caso completo, con el prompt y la plantilla gratis.</p>'
            f'<ol class="capitulos">{"".join(caps)}</ol></div></div></div></div></section>')

def pag_casos(G):
    e = G.e
    tarjetas = "".join(G.tarjeta(c) for c in G.publicables) + "".join(G.tarjeta(c) for c in G.D["casos"] if c["estado"] != "publicable")
    hay_cortos = bool(cortos_publicados())
    r = REL.get("recopilatorio") or {}
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Casos de IA en Prácticas", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "url": G.SITIO + G.url_caso(c), "name": c["titulo"]} for k, c in enumerate(G.publicables)]}]
    if r.get("youtube_id"):
        ld.append(video_obj(G, r["youtube_id"], r.get("titulo", "Recopilatorio"), "9 casos de IA para el día a día, seguidos y en orden. Para principiantes y sin tecnicismos.",
                            "/img/recopilatorio-og.jpg", DUR.get(r["youtube_id"]), SUBIDAS.get(r["youtube_id"])))
    cuerpo = (f'<section class="casos-cab"><div class="cont"><nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li aria-current="page">Casos</li></ol></nav>'
              f'<div class="cab-sec"><h1>Casos</h1><p class="lead muted">Cada vídeo, un caso de verdad del trabajo o de casa, con el prompt y la plantilla para que lo hagas tú. '
              f'Van de menos a más: empieza por el que te pique.</p>'
              f'<p class="ctas-sec"><a class="btn btn-s btn-peq" href="#empieza">9 casos en 30 minutos</a>{" <a class=\"btn btn-s btn-peq\" href=\"/cortos/\">Cortos de un minuto</a>" if hay_cortos else ""}'
              f' <a class="btn btn-s btn-peq" href="/conectores/">Conectores</a></p></div></div></section>'
              f'{bloque_recopilatorio(G)}'
              f'<section id="todos" class="sec-alt"><div class="cont"><div class="cab-sec"><h2>Todos los casos</h2><p class="muted">Treinta casos, mitad trabajo y mitad casa. Los que aún no han salido, apúntalos y te avisamos.</p></div>'
              f'<div class="rejilla">{tarjetas}</div></div></section>{G.CARRETERA}{G.NEWS}')
    G.escribe("casos/index.html", G.pagina("/casos/", "Casos de IA para el día a día · IA en Prácticas",
              "Tareas reales del trabajo y de casa resueltas con IA paso a paso, con prompt y plantilla gratis. Empieza por 9 casos en 30 minutos.",
              cuerpo, og_img="/img/recopilatorio-og.jpg", jsonld=ld))

# ---------------- conectores ----------------
def desc_corta(d, maximo=155):
    """Meta description sin cortar palabras: frases enteras si caben; si no, hasta la última palabra + «…»."""
    d = " ".join(d.split())
    if len(d) <= maximo: return d
    frases = re.split(r"(?<=[.!?])\s+", d); out = ""
    for f in frases:
        if len(out) + len(f) + (1 if out else 0) > maximo: break
        out = (out + " " + f).strip()
    if len(out) >= 90: return out
    return d[:maximo - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"

def pag_conectores(G):
    e = G.e
    cs = publicos()
    if not cs: return
    tarj = "".join(
        f'<a class="tarjeta" href="{url_con(c)}"><div class="examen"><span>Conectores {c["n"]}</span><span class="ok">{G.CHECK}{e(c["nombre"])}</span></div>'
        f'<img src="/img/con{c["n"]}-640.webp" width="640" height="360" alt="Miniatura: conector {e(c["nombre"])}" loading="lazy" decoding="async">'
        f'<div class="cuerpo"><div class="chips"><span class="chip">Serie Conectores</span>'
        f'{("<span class=\"chip\">" + DUR[c["youtube_id"]] + " min</span>") if c["youtube_id"] in DUR else ""}</div><h3>{e(c["titulo"])}</h3>'
        f'<p class="muted" style="margin:0">Conecta {e(c["nombre"])} a la IA, ponle límites y úsalo de tres formas.</p></div></a>' for c in cs)
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Serie Conectores · IA en Prácticas", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "url": G.SITIO + url_con(c), "name": f"Conector {c['nombre']}"} for k, c in enumerate(cs)]}]
    cuerpo = (f'<section><div class="cont"><nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li aria-current="page">Conectores</li></ol></nav>'
              f'<div class="cab-sec"><h1>Conectores</h1><p class="lead muted">Conecta la IA a las aplicaciones que ya usas (el correo, la agenda, tus documentos, tus diseños, tus tableros, el chat del equipo) '
              f'para que trabaje con tus cosas y no con lo que le pegas. Paso a paso, con límites desde el primer día y con la L puesta.</p></div>'
              f'<div class="caja"><h3>Antes de conectar nada</h3><ol class="pasos"><li><span>Conecta solo cuentas tuyas y solo lo que vayas a usar.</span></li>'
              f'<li><span>Empieza con permisos de solo lectura; lo que cambie cosas, en «preguntar siempre».</span></li>'
              f'<li><span>La disponibilidad depende de tu plan y de tu país: compruébala en tu cuenta. Las pantallas de los vídeos son simulaciones propias.</span></li></ol></div>'
              f'<div class="rejilla" style="margin-top:28px">{tarj}</div></div></section>{G.CARRETERA}{G.NEWS}')
    G.escribe("conectores/index.html", G.pagina("/conectores/", "Conecta la IA a tu correo, agenda y documentos",
              "Conecta Gmail, Google Calendar, Drive, Canva, monday.com, Microsoft 365, Notion y Slack a la IA paso a paso, con límites claros y prompts listos para copiar.",
              cuerpo, og_img="/img/con1-og.jpg", jsonld=ld))
    for c in cs: pag_conector(G, c, cs)

def pag_conector(G, c, cs):
    e = G.e
    n = c["n"]; f = _ficha(n); tit_yt, desc_yt = _meta(n)
    dur = DUR.get(c["youtube_id"], "")
    nombre = c["nombre"]
    h1 = f"Conecta {nombre} a la IA"
    may = lambda s: s[:1].upper() + s[1:] if s else s
    pasos = [("Pulsa «+»" if p.strip() == "«+»" else may(p.strip())) for p in (f.get("Cómo se conecta") or "").split("›") if p.strip()]
    permisos = [may(p.strip()) for p in (f.get("Permisos recomendados para empezar") or f.get("Permisos recomendados") or "").split("·") if p.strip()]
    seguridad = [may(p.strip()) for p in (f.get("Seguridad") or "").split("·") if p.strip()]
    prompts = [p for p in B.get("prompts", []) if p.get("conector") == c["id"]]
    lista_p = "".join(f'<li><a href="/prompts/{p["slug"]}/">{e((lambda s: s[:1].upper() + s[1:])(re.sub(r"^Prompt para ", "", p["titulo"]).rstrip(")").split(" (conector")[0]))}</a>'
                      f'<span class="muted"> · {e(p.get("para", ""))}</span></li>' for p in prompts)
    # relaciones: requisitos previos (relaciones_videos.json) y el siguiente de la serie
    rel = next((x for x in REL.get("propuestas", []) + REL.get("conectores", []) if x.get("youtube_id") == c["youtube_id"]), {})
    req = [next((k for k in cs if k["youtube_id"] == r.get("youtube_id")), None) for r in rel.get("requisitos", [])]
    req = [(k, r.get("motivo", "")) for k, r in zip(req, rel.get("requisitos", [])) if k]
    sig = next((k for k in cs if k["n"] == n + 1), None)
    ant = next((k for k in cs if k["n"] == n - 1), None)
    rels = ""
    for et, k, mot in ([("Antes, este", k, m) for k, m in req] + ([("Siguiente conector", sig, "")] if sig else []) + ([("Conector anterior", ant, "")] if ant and not req else [])):
        rels += (f'<a class="tarjeta" href="{url_con(k)}"><div class="examen"><span>{e(et)}</span><span>Conectores {k["n"]}</span></div>'
                 f'<img src="/img/con{k["n"]}-640.webp" width="640" height="360" alt="Miniatura: conector {e(k["nombre"])}" loading="lazy" decoding="async">'
                 f'<div class="cuerpo"><h3>{e(k["nombre"])}: {e(k["titulo"])}</h3>{f"<p class=\"muted\" style=\"margin:0\">{e(mot)}</p>" if mot else ""}</div></a>')
    rels = f'<section class="relacionados"><h2>Sigue practicando</h2><div class="rejilla">{rels}</div></section>' if rels else ""
    desc = desc_yt or f"Conecta {nombre} a la IA paso a paso, con límites y prompts listos para copiar."
    cuerpo = f"""<div class="cont"><nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li><a href="/conectores/">Conectores</a></li><li aria-current="page">{e(nombre)}</li></ol></nav>
<header class="caso-cab"><div class="chips" style="margin-bottom:12px"><span class="chip">Conectores {n}</span><span class="chip">En el trabajo</span>{f'<span class="chip">{e(dur)} min</span>' if dur else ''}</div>
<h1>{e(h1)}: {e(c['titulo'][:1].lower() + c['titulo'][1:])}</h1><p class="lead muted" style="font-size:1.15rem;max-width:40em">{e(desc)}</p></header>
<div class="dos-col"><div>
{G.video(c['youtube_id'], f"con{n}", tit_yt or h1, dur, principal=True)}
<p class="muted peq" style="margin-top:10px">Las pantallas del vídeo son simulaciones propias con datos inventados: tu pantalla puede verse distinta. La disponibilidad del conector depende de tu plan y de tu país.</p>
{G.franja_news(f"con-{n}", titulo="Te mandamos la ficha de este conector", texto="Pasos, permisos recomendados y los prompts del vídeo. Gratis con la newsletter: un caso nuevo cada semana.")}
<h2 style="margin-top:36px">Para qué sirve</h2><p>{e(may(f.get('Qué hace', 'para que la IA trabaje con tus cosas de ' + nombre + ' sin copiar y pegar')))}.</p>
{f'<h2>Cómo se conecta</h2><div class="caja"><ol class="pasos">{"".join(f"<li><span>{e(p)}</span></li>" for p in pasos)}</ol></div>' if pasos else ''}
{f'<h2>Límites recomendados</h2><div class="caja"><ul class="limites">{"".join(f"<li>{e(p)}</li>" for p in permisos + seguridad)}</ul></div>' if permisos or seguridad else ''}
{f'<h2>Prompts para copiar</h2><div class="caja"><ul class="lista-prompts">{lista_p}</ul><p style="margin:12px 0 0"><a class="btn btn-s btn-peq" href="/prompts/conectores/{c["id"]}/">Ver los prompts de {e(nombre)}</a></p></div>' if prompts else ''}
</div><aside>
{caja_corto_con(G, c)}<div class="caja"><h3>Ficha del conector</h3><p>Los pasos, los permisos recomendados y todos los prompts del vídeo en una ficha para tener a mano. Te llega gratis con la newsletter.</p><a class="btn btn-p btn-peq" href="{G.sus('ficha_conector', f"con-{n}")}" rel="noopener">Quiero la ficha</a></div>
{caja_recomendacion(G, c)}
{G.CAJA_GUIA if getattr(G, 'GUIA_PUBLICA', False) else ''}
<div class="caja"><h3>¿Te ha servido?</h3><p>Cada semana, un caso nuevo en tu correo.</p><a class="btn btn-s btn-peq" href="{G.sus('caja_lateral', f"con-{n}")}" rel="noopener">Apúntate</a></div>
</aside></div>{rels}</div>{G.CARRETERA}{G.NEWS}"""
    url = url_con(c)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Inicio", "item": G.SITIO + "/"},
              {"@type": "ListItem", "position": 2, "name": "Conectores", "item": G.SITIO + "/conectores/"},
              {"@type": "ListItem", "position": 3, "name": nombre, "item": G.SITIO + url}]},
          video_obj(G, c["youtube_id"], tit_yt or h1, desc, f"/img/con{n}-og.jpg", dur, SUBIDAS.get(c["youtube_id"]))]
    titulo = f"Conecta {nombre} a la IA, paso a paso · IA en Prácticas"
    if len(titulo) > 60: titulo = f"Conecta {nombre} a la IA, paso a paso"
    G.escribe(f"conectores/{SLUG.get(c['id'], c['id'])}/index.html", G.pagina(url, titulo, DESC_SEO.get(c["id"]) or desc_corta(desc), cuerpo, og_img=f"/img/con{n}-og.jpg", jsonld=ld, tipo="article"))

# ---------------- para generar.py ----------------
def construir(G):
    pag_casos(G); pag_conectores(G); pag_cortos(G)

def urls(G, ultimo):
    xs0 = [(x.get("fecha") or "")[:10] for x in cortos_publicados()]
    out = [("/casos/", max(xs0 + [ultimo]))]
    cs = publicos()
    if cs:
        out.append(("/conectores/", max(SUBIDAS.get(c["youtube_id"], ultimo) for c in cs)))
        out += [(url_con(c), SUBIDAS.get(c["youtube_id"], ultimo)) for c in cs]
    xs = cortos_publicados()
    out.append(("/cortos/", max([(x.get("fecha") or "")[:10] for x in xs] + [ultimo])))
    return out
