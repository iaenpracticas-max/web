# -*- coding: utf-8 -*-
"""Pieza enlazable «Qué datos no pegar nunca en una IA (y cómo taparlos)». La llama generar.py.
ESTADO = "borrador": noindex, sin canonical, fuera del menú y del sitemap. Para publicarla: ESTADO = "publicable" (y añadirla al sitemap/menú)."""
ESTADO = "publicable"   # publicada el 11/12/2026 (OK de Dani, IN-17)
FECHA = "2026-12-11"
RUTA = "/datos-que-no-pegar-en-una-ia/"
TITULO = "Qué datos no pegar nunca en una IA (y cómo taparlos)"
DESC = "Guía práctica para principiantes: los 10 tipos de datos que no conviene pegar en un asistente de IA, cómo taparlos en un minuto y una lista para imprimir."

NO_PEGAR = [
 ("Contraseñas y códigos", "Contraseñas, PIN, códigos de verificación por SMS o de apps de autenticación, respuestas de seguridad.", "No hay forma segura de «taparlos»: simplemente no van. Si necesitas ayuda con un acceso, describe el problema sin la clave."),
 ("Datos bancarios y de tarjeta", "IBAN completo, número de tarjeta, fecha de caducidad, CVV, capturas de la app del banco.", "Sustitúyelos por [IBAN] o «mi cuenta». Para entender un movimiento, basta con el concepto y el importe redondeado."),
 ("Documentos de identidad", "DNI, NIE, pasaporte, número de la Seguridad Social, carné de conducir.", "Pon [DNI] o quítalo. Casi nunca hace falta para lo que le pides."),
 ("Datos de salud", "Diagnósticos, informes médicos, medicación, bajas, tuyos o de otras personas.", "Pregunta en general («¿qué significa este término de un análisis?») sin nombre, fechas ni informe completo. Y lo médico, con tu médico."),
 ("Datos de otras personas", "Nombres con teléfono, correo o dirección de clientes, compañeros, vecinos o familia.", "Usa papeles en vez de nombres: «el cliente», «mi jefa», «el vecino del 3.º». Si hace falta un nombre, inventa uno."),
 ("Información confidencial del trabajo", "Contratos, precios internos, datos de clientes, documentos marcados como internos o confidenciales.", "Mira antes qué permite tu empresa. Si no lo sabes, resume con tus palabras y quita cifras y nombres."),
 ("Direcciones y ubicación", "Dirección completa, código postal con piso y puerta, el código CUPS de la factura de la luz, la matrícula del coche.", "Basta con «vivo en una ciudad mediana» o «piso de 70 m²». El CUPS y la dirección, fuera."),
 ("Fotos y capturas con datos", "Fotos de documentos, capturas de pantalla con nombres, correos o números de cuenta.", "Recorta o tapa antes de subirla. Mejor aún: copia solo el texto que necesitas."),
 ("Datos de menores", "Nombres completos, colegio, fotos, salud o ubicación de niños y niñas.", "Usa la edad y lo que importa para la tarea («mi hija de 11 años»), nada más."),
 ("Claves técnicas y accesos", "Claves de API, tokens, ficheros de configuración con contraseñas, accesos a programas de la empresa.", "Cambia el valor por [CLAVE] antes de pegar nada técnico. Si se te escapa una, cámbiala."),
]

TAPAR = [
 ("Sustituye por etiquetas", "Cambia el dato por una etiqueta entre corchetes: [NOMBRE], [IBAN], [DIRECCIÓN]. La IA entiende igual lo que necesitas y el dato no sale de tu ordenador."),
 ("Quita lo que no hace falta", "Antes de pegar, pregúntate: ¿la IA necesita esto para ayudarme? Casi nunca necesita nombres, números de cuenta ni direcciones."),
 ("Redondea las cifras", "«Unos 900 € al mes» sirve igual que «912,37 €» para casi todo, y no identifica a nadie."),
 ("Resume en vez de pegar", "En lugar del documento entero, cuéntale con tus palabras de qué va y pega solo el párrafo que no entiendes."),
 ("Recorta las imágenes", "Si subes una foto o captura, recórtala para que solo se vea la parte necesaria, o tapa los datos antes."),
 ("Rellena tú al final", "Pide a la IA el texto con huecos ([NOMBRE], [Nº DE PEDIDO]) y pon tú los datos reales en tu correo, no en el chat."),
]

LISTA = ["¿Hay contraseñas, PIN o códigos? → fuera.", "¿Hay números de cuenta, tarjeta o DNI? → [ETIQUETA].", "¿Hay nombres, teléfonos o correos de otras personas? → papeles («el cliente»).",
         "¿Hay datos de salud o de menores? → solo lo imprescindible, sin nombres.", "¿Es información del trabajo? → ¿lo permite mi empresa? Si dudo, resumo.",
         "¿Hay direcciones, CUPS o matrículas? → fuera.", "¿Es una foto o captura? → recortada o tapada.", "¿La IA necesita de verdad este dato para ayudarme? Si no, lo quito."]

FAQ = [
 ("¿Las IA guardan lo que escribo?", "Depende del servicio y de tus ajustes: lo que escribes puede quedar en tu historial, revisarse por seguridad o, en algunos casos y según la configuración, usarse para mejorar los modelos. Revisa los ajustes de privacidad de tu asistente. La regla sencilla: no pegues nada que no quieras ver fuera de tu ordenador."),
 ("¿Y si ya he pegado algo que no debía?", "Borra esa conversación, y si era una contraseña o un código, cámbialo cuanto antes. Si eran datos del banco o de una tarjeta, avisa a tu banco. Si eran datos de tu empresa, cuéntaselo a quien corresponda: es mejor avisar pronto."),
 ("¿Puedo pedirle a la IA que me anonimice un documento?", "Si para eso tienes que pegarle el documento con los datos, ya los has pegado. Mejor tápalos tú antes (con las técnicas de arriba) y luego pídele lo que necesites."),
 ("¿En el trabajo da igual si uso mi cuenta personal?", "No. Muchas empresas tienen normas sobre qué herramientas y qué datos se pueden usar. Pregunta antes de pegar nada del trabajo en una cuenta personal."),
]

def construir(g):
    """g = módulo generar (usa su pagina() y escribe() para el mismo estilo)."""
    e = g.e
    ej_antes = "Factura de Tomás García López, C/ Mayor 12, 3.º B, 28013 Madrid. CUPS ES0021000012345678AB. IBAN ES12 3456 7890 1234 5678 9012. Potencia 4,6 kW, consumo 310 kWh, total 98,37 €. ¿Por qué pago tanto?"
    ej_despues = "Mi factura de la luz de este mes (sin datos personales): potencia contratada 4,6 kW, consumo unos 310 kWh (el mes pasado unos 220), total unos 98 €. ¿Por qué pago tanto si casi no he estado en casa?"
    citas = ["Si no lo pondrías en una postal, no lo pegues en un chat.", "La IA casi nunca necesita tu nombre, tu cuenta ni tu dirección para ayudarte.", "Pide el texto con huecos y rellénalo tú fuera del chat."]
    lista = "".join(f'<li><span class="casilla" aria-hidden="true"></span>{e(x)}</li>' for x in LISTA)
    no_pegar = "".join(f'<div class="dato"><div class="n">{i}</div><div><h3>{e(t)}</h3><p class="muted">{e(q)}</p><p><b>Cómo:</b> {e(c)}</p></div></div>' for i, (t, q, c) in enumerate(NO_PEGAR, 1))
    tapar = "".join(f'<li><b>{e(t)}.</b> {e(d)}</li>' for t, d in TAPAR)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    cuerpo = f"""<style>
.gd .aviso-b{{background:#FFF3CF;border:2px dashed var(--rojo);border-radius:12px;padding:10px 14px;margin:0 0 18px;color:var(--tinta)}}
.gd .regla{{background:var(--tinta);color:#fff;border-left:10px solid var(--amarillo);border-radius:14px;padding:18px 22px;font:800 1.35rem var(--f-tit);margin:18px 0}}
.gd .dato{{display:grid;grid-template-columns:48px 1fr;gap:14px;background:var(--card);border:2px solid var(--bd);border-radius:16px;padding:16px 18px;margin:12px 0}}
.gd .dato .n{{width:44px;height:44px;border-radius:50%;background:var(--rojo);color:#fff;font:800 1.2rem var(--f-tit);display:grid;place-items:center}}
.gd .dato h3{{margin:0 0 4px}}.gd .dato p{{margin:.2em 0}}
.gd .ej{{display:grid;gap:14px}}@media (min-width:860px){{.gd .ej{{grid-template-columns:1fr 1fr}}}}
.gd .ej div{{border-radius:14px;padding:14px 16px;border:2px solid}}.gd .ej .mal{{border-color:var(--rojo);background:#F9E1E1;color:var(--tinta)}}.gd .ej .bien{{border-color:var(--verde-cl);background:var(--suave)}}
.gd blockquote{{margin:10px 0;padding:10px 16px;border-left:6px solid var(--verde);background:var(--card);border-radius:0 12px 12px 0;font-weight:600}}
.gd .imprimible{{background:#fff;color:#16202A;border:3px solid var(--tinta);border-radius:18px;padding:22px 24px;box-shadow:var(--sombra)}}
.gd .imprimible ul{{list-style:none;padding:0;margin:10px 0}}.gd .imprimible li{{display:flex;gap:12px;align-items:flex-start;margin:10px 0}}
.gd .casilla{{flex:none;width:22px;height:22px;border:3px solid #1F8A4C;border-radius:5px;margin-top:2px}}
@media print{{.cab,.pie,.arriba,.miga,.gd > :not(.imprimible),.no-print{{display:none!important}}body{{background:#fff}}.gd .imprimible{{box-shadow:none;border-width:2px}}}}
</style>
<div class="cont legal gd">{'<p class="aviso-b no-print"><b>BORRADOR</b> · no indexada, fuera del menú y del sitemap. Pendiente de revisión.</p>' if ESTADO == "borrador" else ''}
<nav class="miga no-print" aria-label="Ruta"><ol><li><a href="/">Inicio</a></li><li aria-current="page">Guía: datos que no pegar</li></ol></nav>
<h1>{e(TITULO)}</h1>
<p class="lead muted">Una guía práctica para usar la IA sin regalar tus datos (ni los de los demás). Diez cosas que no conviene pegar nunca, cómo taparlas en un minuto y una lista para imprimir y tener al lado del ordenador.</p>
<div class="regla">Regla de oro: si no lo pondrías en una postal, no lo pegues en un chat.</div>
<h2>Por qué importa</h2>
<p>Lo que escribes en un asistente de IA sale de tu ordenador. Según el servicio y tus ajustes, puede quedarse en tu historial, revisarse por seguridad o usarse para mejorar los modelos. Además, muchas veces lo que pegamos no es solo nuestro: son datos de clientes, compañeros o familia que no nos han dado permiso. La buena noticia: casi nunca hacen falta para que la IA te ayude.</p>
<h2>Los 10 datos que no pegar nunca</h2>{no_pegar}
<h2>Cómo taparlos en un minuto</h2><ol>{tapar}</ol>
<h2>Ejemplo: la misma pregunta, con y sin datos</h2>
<div class="ej"><div class="mal"><b>Así no</b><p>{e(ej_antes)}</p></div><div class="bien"><b>Así sí</b><p>{e(ej_despues)}</p></div></div>
<p class="muted">La respuesta útil es la misma: la IA no necesita el nombre, la dirección, el CUPS ni el IBAN para explicarte por qué ha subido la factura. (Datos inventados.)</p>
<h2>Para citar</h2>{''.join(f'<blockquote>{e(c)}</blockquote>' for c in citas)}
<h2 id="lista">Lista para imprimir</h2>
<div class="imprimible"><b style="font:800 1.3rem var(--f-tit)">Antes de pegar nada en una IA</b><ul>{lista}</ul>
<p style="margin:0;font-size:.9rem">IA en Prácticas · iaenpracticas.com · IA para principiantes</p></div>
<p class="no-print" style="margin-top:14px"><button class="btn btn-s btn-peq" type="button" onclick="window.print()">Imprimir la lista</button></p>
<div class="no-print">{g.franja_news("guia_datos", titulo="Usa la IA sin regalar tus datos, cada semana", texto="Un caso práctico a la semana, con la plantilla lista para rellenar fuera del chat. Gratis, sin spam y con «Los 10 prompts de supervivencia» de regalo.")}</div>
<h2>Practica sin datos reales</h2>
<p>Dos casos del canal donde esta guía se nota en seguida:</p>
<ul><li><a href="/casos/entender-la-factura-de-la-luz-con-ia/">Entender la factura de la luz con IA</a>: qué tapar antes de pegar la factura (CUPS, dirección, IBAN).</li>
<li><a href="/casos/resumir-un-documento-largo-con-ia-para-principiantes/">Resumir un documento largo con IA</a>: cómo resumir sin pegar información confidencial del trabajo.</li></ul>
<p>Y en la <a href="/prompts/">biblioteca de prompts</a>, todas las plantillas vienen con huecos [ASÍ] para que pongas tú los datos fuera del chat.</p>
<h2>Preguntas frecuentes</h2>{faq}
<p class="muted" style="margin-top:28px">Esta guía es divulgativa y no sustituye al asesoramiento legal ni a las normas de tu empresa.</p></div>{g.CARRETERA}{g.NEWS}"""
    publica = ESTADO != "borrador"
    url = g.SITIO + RUTA
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": TITULO, "description": DESC, "inLanguage": "es", "datePublished": FECHA, "dateModified": FECHA,
           "mainEntityOfPage": url, "image": [g.SITIO + "/img/presentacion-og.jpg"],
           "author": {"@type": "Organization", "name": "IA en Prácticas", "url": g.SITIO + "/"},
           "publisher": {"@type": "Organization", "name": "IA en Prácticas", "logo": {"@type": "ImageObject", "url": g.SITIO + "/apple-touch-icon.png"}}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Inicio", "item": g.SITIO + "/"},
              {"@type": "ListItem", "position": 2, "name": "Guía: datos que no pegar en una IA", "item": url}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    g.escribe(RUTA.strip("/") + "/index.html", g.pagina(RUTA, f"{TITULO} · IA en Prácticas", DESC, cuerpo, jsonld=ld, tipo="article", indexar=publica))
    return RUTA, publica
