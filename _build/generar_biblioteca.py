# -*- coding: utf-8 -*-
"""Biblioteca de prompts (IN-01) y lista de espera del Pack (IN-04) · BORRADOR.
Reutiliza la plantilla común de generar.py. Las páginas salen con noindex, sin enlace en el menú y fuera del sitemap
hasta que Dani las apruebe (IN-20). Al aprobar: borrador=False en prompts.json/pack.json, enlace en el menú y en el sitemap.
Uso: python web/_build/generar_biblioteca.py
Estructura de URLs:
  /prompts/                      portada de la biblioteca (filtros)
  /prompts/casa/  /prompts/trabajo/            por ámbito
  /prompts/conectores/  /prompts/conectores/<id>/   por conector
  /prompts/<slug>/               una URL por prompt
  /pack/                         lista de espera del «Pack de plantillas»"""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar as G   # plantilla común (pagina, escribe, e, iconos, datos de casos)

WEB = G.WEB; e = G.e; D = G.D
B = json.loads((WEB / "prompts.json").read_text(encoding="utf-8"))
PK = json.loads((WEB / "pack.json").read_text(encoding="utf-8"))
BORRADOR = B.get("estado") == "borrador"
CASOS = {c["n"]: c for c in D["casos"]}
CON = {c["id"]: c for c in B["conectores"]}
AF = {p["id"]: p for p in json.loads((WEB.parent / "ingresos" / "afiliados.json").read_text(encoding="utf-8"))["programas"]}
P = B["prompts"]
url_p = lambda p: f"/prompts/{p['slug']}/"
TIPO = {"prompt": "Prompt del vídeo", "seguimiento": "Para seguir la conversación", "básico": "Básico", "intermedio": "Intermedio", "combo": "Combo"}
NEWS_URL = D["newsletter"] + "?utm_source=web&utm_medium=biblioteca"

def aviso_borrador(que="Esta página"):
    if not BORRADOR: return ""
    return (f'<div class="borrador" role="note"><b>BORRADOR · sin publicar.</b> {que} no está enlazada desde el menú ni en el sitemap y lleva «noindex». '
            'Pendiente de revisión de Dani (IN-20).</div>')

def plantilla_html(t):
    return re.sub(r"\[([^\]]+)\]", lambda m: f'<span class="hueco">[{e(m.group(1))}]</span>', e(t))

def chips_p(p, ambito=True):
    s = f'<span class="chip {"casa" if p["ambito"] == "casa" else ""}">{"En casa" if p["ambito"] == "casa" else "En el trabajo"}</span>' if ambito else ""
    s += f'<span class="chip">{TIPO[p["tipo"]]}</span>'
    if p["caso"]: s += f'<span class="chip">Caso {p["caso"]}</span>'
    if p["conector"]: s += f'<span class="chip">Conector {e(CON[p["conector"]]["nombre"])}</span>'
    return s

def tarjeta_p(p):
    return (f'<a class="tarjeta tarjeta-prompt" href="{url_p(p)}"><div class="examen"><span>Prompt {p["n"]:02d}</span>'
            f'<span class="ok">{G.CHECK}{"Casa" if p["ambito"] == "casa" else "Trabajo"}</span></div>'
            f'<div class="cuerpo"><div class="chips">{chips_p(p, ambito=False)}</div><h3>{e((lambda s: s[:1].upper() + s[1:])(p["titulo"].replace("Prompt para ", "")))}</h3>'
            f'<p class="muted" style="margin:0">{e(p["para"])}</p></div></a>')

def filtros(activo):
    items = [("todos", "/prompts/", "Todos"), ("casa", "/prompts/casa/", "En casa"), ("trabajo", "/prompts/trabajo/", "En el trabajo"), ("conectores", "/prompts/conectores/", "Con conectores")]
    return '<nav class="filtros" aria-label="Filtrar prompts">' + "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == activo else ""}>{t}</a>' for k, h, t in items) + "</nav>"

def caja_news(texto="Cada semana, un caso nuevo y su prompt listo para copiar. De regalo: «Los 10 prompts de supervivencia»."):
    return f'<div class="caja"><h3>¿Te ha servido?</h3><p>{texto}</p><a class="btn btn-s btn-peq" href="{NEWS_URL}" rel="noopener">Apúntate gratis</a></div>'

def caja_afiliado(con):
    """Caja del enlace de recomendación. Texto propio por conector en «afiliado_caja» ({titulo, texto, boton}); si no, el de Google Workspace."""
    pid = con.get("afiliado")
    if not pid or pid not in AF or not AF[pid].get("enlace") or "activo" not in AF[pid].get("estado", ""): return ""
    cj = con.get("afiliado_caja") or {"titulo": "¿Aún sin correo de empresa?",
                                      "texto": f'Los conectores de {con["nombre"]} funcionan igual con una cuenta de Google Workspace (correo con tu dominio, Drive y Calendar de empresa).',
                                      "boton": "Ver Google Workspace"}
    return (f'<div class="caja recomendacion"><h3>{e(cj["titulo"])}</h3><p>{e(cj["texto"])}</p>'
            f'<a class="btn btn-p btn-peq" href="{e(AF[pid]["enlace"])}" rel="sponsored noopener" target="_blank">{e(cj["boton"])}</a>'
            f'<p class="muted peq">Enlace de recomendación: si contratas desde él, el canal puede recibir una comisión. A ti no te cuesta más.</p></div>')

def caja_video(p):
    if p["caso"]:
        c = CASOS[p["caso"]]
        if c["estado"] == "publicable" and c.get("youtube_id") and c["youtube_id"] != "PENDIENTE":   # el vídeo ya va incrustado bajo el prompt
            return (f'<div class="caja"><h3>Del caso {c["n"]}</h3><p>Este prompt sale de «{e(c["titulo"])}». En la ficha del caso tienes la plantilla y el descargable.</p>'
                    f'<a class="btn btn-p btn-peq" href="/casos/{c["slug"]}/">Ver el caso {c["n"]}</a></div>')
        if c["estado"] == "publicable":
            return (f'<div class="caja"><h3>Lo ves en el vídeo</h3><a class="mini-caso" href="/casos/{c["slug"]}/"><img src="/img/{c["miniatura"]}-640.webp" width="640" height="360" alt="" loading="lazy">'
                    f'<span>Caso {c["n"]} · {e(c["titulo"])}</span></a></div>')
        return f'<div class="caja"><h3>Lo ves en el vídeo</h3><p>Caso {c["n"]} · {e(c["titulo"])}: <b>en preparación</b>. Apúntate a la newsletter y te avisamos.</p></div>'
    con = CON[p["conector"]]
    if con.get("video_publico") and con.get("youtube_id"):
        return (f'<div class="caja"><h3>Lo ves en el vídeo</h3><p>Serie Conectores {con["n"]} · {e(con["nombre"])}: «{e(con["titulo"])}».</p>'
                f'<a class="btn btn-p btn-peq" href="/conectores/{ {"calendar": "google-calendar", "drive": "google-drive"}.get(con["id"], con["id"]) }/">Ver la ficha del conector</a></div>')
    return f'<div class="caja"><h3>Lo ves en el vídeo</h3><p>Serie Conectores {con["n"]} · {e(con["nombre"])}: «{e(con["titulo"])}». <b>Muy pronto</b> en el canal.</p></div>'

def video_caso(p):
    """Vídeo del caso del que sale el prompt, con la misma fachada «clic para cargar» que las fichas de caso (lite, sin autoplay al cargar)."""
    c = CASOS.get(p["caso"]) if p["caso"] else None
    if not c or c["estado"] != "publicable" or not c.get("youtube_id") or c["youtube_id"] == "PENDIENTE": return ""
    dur = c.get("duracion", "")
    return (f'<h2 style="margin-top:36px">Míralo en el caso completo{f" ({e(dur)} min)" if dur else ""}</h2>'
            f'<div class="video-prompt">{G.video(c["youtube_id"], c["miniatura"], c["titulo"], dur)}</div>'
            f'<p class="muted peq" style="margin-top:10px">Caso {c["n"]} · <a href="/casos/{c["slug"]}/">{e(c["titulo"])}</a>: el caso entero, con la plantilla y el descargable.</p>')

def relacionados(p):
    mismos = [q for q in P if q is not p and ((p["caso"] and q["caso"] == p["caso"]) or (p["conector"] and q["conector"] == p["conector"]))]
    if len(mismos) < 3: mismos += [q for q in P if q is not p and q not in mismos and q["ambito"] == p["ambito"]][: 3 - len(mismos)]
    return mismos[:3]

CONSEJOS_BASE = {
    "casa": ["Quita nombres, direcciones y datos personales antes de pegar nada.", "Si no te convence, no empieces de cero: pídele cambios como a un compañero."],
    "trabajo": ["No pegues datos de clientes ni documentos confidenciales sin permiso de tu empresa.", "Revisa antes de usarlo: ¿es verdad?, ¿suena a ti?, ¿falta algo?"],
    "conector": ["Conecta solo lo que necesites y revisa qué permisos le das.", "Pide que te diga de dónde saca cada dato y comprueba uno o dos."],
}

def pag_prompt(p):
    consejos = p["consejos"] or CONSEJOS_BASE["conector" if p["conector"] else p["ambito"]]
    miga_cat = ("Con conectores", "/prompts/conectores/") if p["conector"] else (("En casa", "/prompts/casa/") if p["ambito"] == "casa" else ("En el trabajo", "/prompts/trabajo/"))
    ejemplo = (f'<details><summary>Ver el ejemplo tal cual sale en el vídeo</summary><div class="prompt" id="ejemplo">{e(p["ejemplo"])}</div>'
               f'<p class="muted peq">Personas y empresas inventadas.</p></details>') if p["ejemplo"] else ""
    cuerpo = f"""<div class="cont">{aviso_borrador("Esta ficha")}<nav class="miga" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li><a href="/prompts/">Prompts</a></li><li><a href="{miga_cat[1]}">{miga_cat[0]}</a></li><li aria-current="page">Prompt {p['n']:02d}</li></ol></nav>
<header class="caso-cab"><div class="chips" style="margin-bottom:12px">{chips_p(p)}</div><h1>{e(p['titulo'])}</h1><p class="lead muted" style="font-size:1.15rem;max-width:40em">{e(p['para'])}</p></header>
<div class="dos-col"><div>
<h2>El prompt</h2><p class="muted">Copia, cambia lo que va entre corchetes amarillos y pégalo en tu asistente de IA.</p>
<div class="prompt" id="prompt">{plantilla_html(p['plantilla'])}</div><button class="btn btn-s btn-peq copiar" type="button" data-copiar="prompt" hidden>Copiar el prompt</button>
{f'<p class="nota-prompt">{e(p["nota"])}</p>' if p["nota"] else ""}
{video_caso(p)}
<h2 style="margin-top:36px">Consejos</h2><div class="caja"><ol class="pasos">{"".join(f"<li><span>{e(c)}</span></li>" for c in consejos)}</ol></div>
{ejemplo}
<h2 style="margin-top:36px">Siguientes prompts</h2><div class="rejilla rejilla-prompts">{"".join(tarjeta_p(q) for q in relacionados(p))}</div>
</div><aside>{caja_video(p)}{caja_afiliado(CON[p["conector"]]) if p["conector"] else ""}{G.CAJA_GUIA if getattr(G, "GUIA_PUBLICA", False) else ""}{caja_news()}</aside></div></div>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": G.SITIO + "/"},
        {"@type": "ListItem", "position": 2, "name": "Prompts", "item": G.SITIO + "/prompts/"},
        {"@type": "ListItem", "position": 3, "name": p["titulo"], "item": G.SITIO + url_p(p)}]}]
    G.escribe(f"prompts/{p['slug']}/index.html", G.pagina(url_p(p), f"{p['titulo']} · IA en Prácticas", p["para"], cuerpo, jsonld=ld, indexar=not BORRADOR))

def pag_lista(ruta, fichero, titulo, h1, lead, prompts, activo, extra=""):
    cuerpo = f"""<section><div class="cont">{aviso_borrador()}<div class="cab-sec"><h1>{h1}</h1><p class="lead muted">{lead}</p></div>{filtros(activo)}{extra}
<div class="rejilla rejilla-prompts">{"".join(tarjeta_p(p) for p in prompts)}</div></div></section>{G.NEWS}"""
    G.escribe(fichero, G.pagina(ruta, titulo, lead, cuerpo, indexar=not BORRADOR))

def biblioteca():
    n = len(P)
    pag_lista("/prompts/", "prompts/index.html", "Biblioteca de prompts para principiantes · IA en Prácticas", "Biblioteca de prompts",
              f"{n} prompts listos para copiar, sacados de los casos del canal. Cambia lo que va entre corchetes amarillos y listo.", P, "todos")
    pag_lista("/prompts/casa/", "prompts/casa/index.html", "Prompts para casa · IA en Prácticas", "Prompts para casa",
              "Cenas, compras, la semana de la familia, el grupo de vecinos o la factura de la luz.", [p for p in P if p["ambito"] == "casa" and not p["conector"]], "casa")
    pag_lista("/prompts/trabajo/", "prompts/trabajo/index.html", "Prompts para el trabajo · IA en Prácticas", "Prompts para el trabajo",
              "Correos difíciles, documentos largos, reuniones y actas.", [p for p in P if p["ambito"] == "trabajo" and not p["conector"]], "trabajo")
    secciones = "".join(f'<a class="chip chip-grande" href="/prompts/conectores/{c["id"]}/">{e(c["nombre"])}</a>' for c in B["conectores"])
    pag_lista("/prompts/conectores/", "prompts/conectores/index.html", "Prompts con conectores (Gmail, Calendar, Drive, Canva) · IA en Prácticas", "Prompts con conectores",
              "Para cuando la IA puede mirar tu correo, tu agenda, tus documentos o tus diseños. Básico, intermedio y combo de cada uno.",
              [p for p in P if p["conector"]], "conectores", f'<div class="chips" style="margin:-6px 0 22px">{secciones}</div>')
    for c in B["conectores"]:
        ps = [p for p in P if p["conector"] == c["id"]]
        cuerpo = f"""<section><div class="cont">{aviso_borrador()}<div class="cab-sec"><h1>Prompts para el conector de {e(c['nombre'])}</h1><p class="lead muted">Serie Conectores {c['n']} · «{e(c['titulo'])}». Del uso más sencillo al combo con otra aplicación.</p></div>{filtros("conectores")}
<div class="dos-col"><div class="rejilla rejilla-prompts rejilla-2">{"".join(tarjeta_p(p) for p in ps)}</div><aside>{caja_afiliado(c)}{caja_news()}</aside></div></div></section>"""
        G.escribe(f"prompts/conectores/{c['id']}/index.html", G.pagina(f"/prompts/conectores/{c['id']}/", f"Prompts para el conector de {c['nombre']} · IA en Prácticas",
                                                                       f"Prompts para usar la IA con {c['nombre']}: básico, intermedio y combo.", cuerpo, indexar=not BORRADOR))
    for p in P: pag_prompt(p)

def pack():
    src = WEB.parent / PK["portada"]
    if src.exists():
        from PIL import Image
        im = Image.open(src).convert("RGB")
        im.save(WEB / "img" / "pack.webp", "WEBP", quality=86, method=6)
        im.resize((640, 360), Image.LANCZOS).save(WEB / "img" / "pack-640.webp", "WEBP", quality=84, method=6)
    form = PK.get("beehiiv_embed", "").strip()
    if form:
        alta = f'<iframe class="form-beehiiv" src="{e(form)}" title="Formulario: lista de espera del Pack" loading="lazy"></iframe>'
    else:
        alta = (f'<a class="btn btn-p" href="{e(PK["alta_provisional"])}" rel="noopener" target="_blank">Apúntate a la lista de espera</a>'
                + ('<p class="borrador peq"><b>Pendiente:</b> aquí irá el formulario de beehiiv con la etiqueta «lista-pack» (ver IN-40). '
                   'Mientras tanto, el botón lleva a la suscripción general con UTM <code>utm_campaign=lista_pack</code>.</p>' if BORRADOR else ""))
    incl = "".join(f"<li><span>{e(x)}</span></li>" for x in PK["incluye"])
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in PK["faq"])
    cuerpo = f"""<div class="cont">{aviso_borrador()}
<section class="hero pack-hero"><div class="cont-int"><div><span class="etiqueta">PACK DE PLANTILLAS · PRÓXIMAMENTE</span>
<h1>{e(PK['titulo'])}</h1><p class="lead">{e(PK['subtitulo'])}</p>
<div class="ctas">{alta}</div><p class="muted peq">{e(PK['letra_pequena'])}</p></div>
<div><img class="pack-portada" src="/img/pack.webp" width="1280" height="720" alt="Portada del pack «Con la L puesta»"></div></div></section>
<div class="dos-col"><div><h2>Qué incluye</h2><div class="caja"><ol class="pasos">{incl}</ol></div>
<h2 style="margin-top:36px">Para quién es</h2><p>{e(PK['para_quien'])}</p>
<h2 style="margin-top:36px">Preguntas frecuentes</h2>{faq}</div>
<aside><div class="caja"><h3>¿Quieres probar antes?</h3><p>Las plantillas de cada caso son gratis en la biblioteca de prompts.</p><a class="btn btn-s btn-peq" href="/prompts/">Ver la biblioteca</a></div>{caja_news()}</aside></div></div>"""
    G.escribe("pack/index.html", G.pagina("/pack/", f"{PK['titulo']} · lista de espera · IA en Prácticas", PK["subtitulo"], cuerpo, og_img="/img/pack.webp", indexar=not BORRADOR))

if __name__ == "__main__":
    biblioteca(); pack()
    print("biblioteca:", len(P), "fichas +", 4 + len(B["conectores"]), "listados · pack: 1 página ·", "BORRADOR (noindex, sin menú)" if BORRADOR else "PUBLICABLE")
