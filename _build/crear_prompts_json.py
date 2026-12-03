# -*- coding: utf-8 -*-
"""Crea web/prompts.json (biblioteca de prompts, borrador) a partir de las plantillas redactadas aquí y de los
prompts exactos de los guiones (campo «ejemplo»). Se ejecuta una vez; después, prompts.json es la fuente de verdad
y se edita a mano (o se amplía con este script si se añaden casos)."""
import json, os, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
G = RAIZ / "guiones"

def exacto(fichero, marca):
    """Primer bloque «> ...» después de la línea que contiene `marca`."""
    t = (G / fichero).read_text(encoding="utf-8").splitlines()
    dentro = False
    for l in t:
        if marca in l: dentro = True; continue
        if dentro and l.startswith("> "): return l[2:].strip()
    return ""

def frase(fichero, prefijo):
    """Frase entre comillas «…» de la línea que empieza por `prefijo` (guiones de Conectores)."""
    for l in (G / "conectores" / fichero).read_text(encoding="utf-8").splitlines():
        if l.startswith(prefijo):
            m = re.search(r"«(.+)»", l); return m.group(1) if m else ""
    return ""

GUION = {1: "piloto_guion.md"} | {n: f"caso{n:02d}_guion.md" for n in range(2, 11)}
P = []
def add(slug, titulo, ambito, plantilla, para, caso=None, conector=None, ejemplo="", tipo="prompt", consejos=None, nota=""):
    P.append({"n": len(P) + 1, "slug": slug, "titulo": titulo, "ambito": ambito, "caso": caso, "conector": conector, "tipo": tipo,
              "para": para, "plantilla": plantilla, "ejemplo": ejemplo, "consejos": consejos or [], "nota": nota, "estado": "borrador"})

M = lambda n: exacto(GUION[n], "Prompt exacto")
S = lambda n: exacto(GUION[n], "Segunda petición exacta")

# ---------------- casos 1-10 ----------------
add("correo-con-una-mala-noticia", "Prompt para escribir un correo con una mala noticia", "trabajo",
    "Trabajo en [tu puesto y tipo de empresa]. Tengo que escribir un correo a [a quién y qué relación tenéis] para avisarle de que [qué ha pasado]. [Contexto que importe: si ya ha pasado antes, si es buen cliente…]. Quiero un tono [amable y profesional], sin excusas largas y sin exagerar las disculpas. Ofrécele estas opciones: [opción 1] o [opción 2]. Máximo [120] palabras. Dame también un asunto para el correo.",
    "Para retrasos, cambios de precio o cualquier noticia que nadie quiere dar, sin sonar seco ni meloso.", caso=1, ejemplo=M(1),
    consejos=["Las opciones las decides tú, no la IA: escríbelas en el prompt.", "No pegues nombres, teléfonos ni números de pedido: añádelos tú al final.", "Antes de enviar, revisa: ¿es verdad?, ¿suena a ti?, ¿falta algo?"])
add("ajustar-el-tono-de-un-correo", "Prompt para ajustar el tono de un correo sin empezar de cero", "trabajo",
    "Hazlo un poco más [cercano / formal / corto], quita [lo que sobra: frases repetidas, disculpas de más…] y [cambio de formato: deja las opciones en una lista corta].",
    "Para cuando el primer borrador casi está, pero no suena a ti.", caso=1, ejemplo=S(1), tipo="seguimiento",
    consejos=["Pide un cambio concreto cada vez: es más fácil ver qué ha cambiado.", "Si te gusta una frase, dilo: «deja igual el primer párrafo»."])
add("cena-con-lo-que-hay-en-la-nevera", "Prompt para hacer la cena con lo que hay en la nevera", "casa",
    "Tengo en la nevera [lo que tengo]. En la despensa hay [lo básico que tienes]. Tengo [tiempo] minutos y [utensilios: una sartén, microondas…]. [Lo que no te gusta o alergias]. Dame [3] ideas de cena para [nº de personas], de la más fácil a la más elaborada, con los pasos cortos y numerados. Dime también qué hago con [lo que caduca antes].",
    "Para cenar algo decente sin bajar al súper, aprovechando lo que caduca.", caso=2, ejemplo=M(2),
    consejos=["Cuanto más concreto con el tiempo y los utensilios, más realistas las ideas.", "Las alergias, siempre en el prompt; y revisa igualmente los ingredientes."])
add("adaptar-una-receta-a-lo-que-falta", "Prompt para adaptar una receta a lo que te falta", "casa",
    "Me gusta la [primera / segunda / tercera] idea, pero no tengo [ingrediente]. Adáptala y dime [algo práctico: cuánto tiempo me queda libre, qué preparo antes…].",
    "Para no descartar una receta por un ingrediente.", caso=2, ejemplo=S(2), tipo="seguimiento")
add("resumir-un-documento-largo", "Prompt para resumir un documento largo en 5 puntos", "trabajo",
    "Te adjunto [qué documento]. [Para qué lo necesitas: mañana tengo una reunión sobre él…] y [tu situación: trabajo en…, en turno de…]. Hazme: 1) un resumen en [5] puntos clave, 2) lo que cambia para [alguien como yo], y 3) [3] preguntas que debería hacer. Al lado de cada punto, indica la página donde lo dice. Si algo no está claro en el documento, dímelo en lugar de suponerlo.",
    "Para llegar a una reunión sabiendo lo importante de un PDF eterno, con las páginas para comprobarlo.", caso=3, ejemplo=M(3),
    consejos=["Pedir la página de cada punto te deja comprobar que no se lo inventa.", "Si el documento es confidencial de tu empresa, pregunta antes si puedes subirlo."])
add("buscar-una-frase-exacta-en-un-documento", "Prompt para encontrar una frase exacta en un documento", "trabajo",
    "¿Hay algo en el documento sobre [tema concreto]? Cítame la frase exacta y la página. Si no aparece, dímelo.",
    "Para ir directo a lo que te preocupa sin leerte todo.", caso=3, ejemplo=S(3), tipo="seguimiento")
add("organizar-la-semana-de-la-familia", "Prompt para organizar la semana de la familia", "casa",
    "Ayúdame a organizar la semana de mi familia. Somos [quiénes, con edades]. [Actividades y horarios de cada uno]. [Horarios de trabajo]. [Restricciones: un solo coche, citas fijas…]. Hazme una tabla de lunes a viernes con quién lleva y quién recoge a cada uno, marca los conflictos y propón una solución para cada uno.",
    "Para que la logística de extraescolares no se decida a gritos cada mañana.", caso=4, ejemplo=M(4),
    consejos=["Pide la respuesta en tabla: se revisa de un vistazo.", "Comprueba los conflictos que marque: los horarios los conoces tú."])
add("replanificar-un-cambio-de-ultima-hora", "Prompt para replanificar cuando hay un cambio de última hora", "casa",
    "Cambio de última hora: [qué cambia, quién y cuándo]. Actualiza la tabla y dime qué cambia.",
    "Para rehacer la semana en segundos cuando alguien sale tarde.", caso=4, ejemplo=S(4), tipo="seguimiento")
add("pedir-un-dia-libre-por-escrito", "Prompt para pedir un día libre por escrito (en tres tonos)", "trabajo",
    "Trabajo en [puesto y empresa]. Tengo que pedirle a [jefe o jefa] el [día] libre para [motivo]. [Cómo es la relación y cómo escribe esa persona]. [Qué dejas resuelto: tareas preparadas, días de vacaciones…]. Escríbeme el mensaje en tres versiones: una formal, una cercana y una muy breve para el chat del trabajo. Máximo [80] palabras cada una.",
    "Para pedir algo sin parecer que pides un riñón.", caso=5, ejemplo=M(5),
    consejos=["Decir qué dejas resuelto hace el mensaje mucho más fácil de aceptar.", "Elige la versión según el canal: correo, chat o en persona."])
add("quitar-rigidez-a-un-mensaje", "Prompt para quitarle rigidez a un mensaje", "trabajo",
    "Me quedo con la versión [formal / cercana], pero quítale [una frase / lo que sobre] y que suene un poco menos [rígida / seria]. Que no parezca que [lo que no quieres transmitir].",
    "Para ese punto medio entre carta al Rey y mensaje de colega.", caso=5, ejemplo=S(5), tipo="seguimiento")
add("lista-de-la-compra-por-pasillos", "Prompt para ordenar la lista de la compra por pasillos", "casa",
    "Esta es mi lista de la compra, tal cual: «[pega tu lista]». Ordénala por pasillos de un supermercado normal ([fruta y verdura, carne, lácteos, despensa, limpieza, higiene]). Junta los repetidos, pon cantidades si se deducen y quita lo que haya tachado. Dámela como lista con casillas para marcar en el móvil.",
    "Para no volver con cuatro paquetes de galletas y sin leche.", caso=6, ejemplo=M(6))
add("lista-de-la-compra-base", "Prompt para crear tu lista de la compra base", "casa",
    "Ahora conviértela en una lista base que pueda reutilizar cada semana, marcando con un asterisco lo que compro casi siempre.",
    "Para no empezar la lista desde cero cada semana.", caso=6, ejemplo=S(6), tipo="seguimiento")
add("orden-del-dia-de-una-reunion", "Prompt para preparar el orden del día de una reunión", "trabajo",
    "Coordino [equipo y contexto] y [cuándo] tengo una reunión con [quiénes]. Dura [30] minutos como máximo. Al acabar quiero tener decidido [objetivo]. Temas: [lista de temas]. Hazme un orden del día con la hora de cada punto, el objetivo y quién lo presenta. Si no cabe todo en [30] minutos, dime qué dejarías fuera.",
    "Para que la reunión no acabe en «hacer otra reunión».", caso=7, ejemplo=M(7),
    consejos=["Escribir el objetivo («al acabar quiero tener decidido…») cambia toda la agenda.", "Pide qué dejaría fuera: así decides tú qué se queda."])
add("convocar-una-reunion-con-un-mensaje", "Prompt para convocar una reunión con un mensaje corto", "trabajo",
    "Conviértelo en un mensaje corto para el equipo con la convocatoria y el orden del día, en tono [cercano], y pídeles que traigan pensado [qué deben preparar].",
    "Para que la gente llegue a la reunión con los deberes hechos.", caso=7, ejemplo=S(7), tipo="seguimiento")
add("mensaje-para-el-grupo-de-vecinos", "Prompt para escribir un mensaje al grupo de vecinos", "casa",
    "Soy [tu papel en la comunidad]. [Qué se ha decidido o qué ha pasado, con cifras y fechas]. Escríbeme un mensaje para el grupo de vecinos: claro, amable y corto, que se lea bien en el móvil. Empieza por el dato, explica el porqué en una frase y termina con qué tiene que hacer cada uno y hasta cuándo. Adelántate a las [dos] preguntas que más van a hacer.",
    "Para comunicar algo incómodo sin que el grupo acabe hablando del felpudo.", caso=8, ejemplo=M(8),
    consejos=["Las cifras y fechas, exactas y escritas por ti.", "Adelantarse a las preguntas ahorra veinte mensajes."])
add("suavizar-un-mensaje-que-suena-frio", "Prompt para suavizar un mensaje que suena frío", "casa",
    "Está muy bien, pero suena un poco a [notificación del banco / circular]. Hazlo algo más cálido, sin alargarlo, y añade al final [lo que quieras añadir].",
    "Para que un aviso suene a persona y no a recibo.", caso=8, ejemplo=S(8), tipo="seguimiento")
add("notas-de-reunion-a-acta-con-tareas", "Prompt para pasar notas de una reunión a un acta con tareas", "trabajo",
    "Estas son mis notas de [la reunión], tal cual las apunté: «[pega tus notas]». Conviértelas en un acta breve con: decisiones, tareas con responsable y fecha, y una lista aparte de lo que no está claro o falta confirmar. No inventes nada que no esté en las notas.",
    "Para que la servilleta de la reunión se convierta en tareas con nombre y fecha.", caso=9, ejemplo=M(9),
    consejos=["«No inventes nada» y la lista de dudas son la clave: lo que falta, se pregunta.", "Si invitas a una IA a la reunión para que tome notas, avisa antes y pide permiso a los asistentes."])
add("tareas-por-persona-desde-un-acta", "Prompt para repartir las tareas de un acta, persona a persona", "trabajo",
    "Con esta acta, prepárame un mensaje corto para cada responsable con sus tareas y fechas, y una pregunta concreta para cada cosa que falte confirmar.",
    "Para que cada uno sepa lo suyo sin leerse el acta entera.", caso=9, tipo="seguimiento", nota="No sale literal en el vídeo: es el paso siguiente natural del caso 9.")
add("entender-la-factura-de-la-luz", "Prompt para entender la factura de la luz", "casa",
    "Esta es mi factura de la luz de este mes, sin mis datos personales. [Periodo, potencia contratada, consumo y el del mes anterior, cada concepto con su importe y el total]. Explícamela como si nunca hubiera visto una factura: qué es cada concepto en una frase, qué parte depende de lo que consumo y qué parte pago aunque no encienda nada. Y dime por qué puede haber subido respecto al mes pasado.",
    "Para saber qué pagas y por qué ha subido, sin diccionario.", caso=10, ejemplo=M(10),
    consejos=["Copia solo los conceptos e importes: nada de nombre, dirección ni CUPS.", "Las cifras, compruébalas con la factura original."])
add("bajar-la-proxima-factura-de-la-luz", "Prompt para bajar la próxima factura de la luz", "casa",
    "Con estos datos, ¿qué [tres] cosas sencillas podría hacer en casa para que la próxima factura baje? Sin obras y sin comprar nada caro.",
    "Para pasar de entender la factura a pagar menos.", caso=10, ejemplo=S(10), tipo="seguimiento")

# ---------------- Conectores 1-4 ----------------
C = [("gmail", "con01_gmail_guion.md"), ("calendar", "con02_calendar_guion.md"), ("drive", "con03_drive_guion.md"), ("canva", "con04_canva_guion.md")]
F = {k: f for k, f in C}
add("correos-que-necesitan-respuesta", "Prompt para saber qué correos necesitan respuesta (conector Gmail)", "trabajo",
    "¿Qué correos de [esta semana] necesitan respuesta? Ordénalos de más a menos urgente y dime en una línea qué pide cada uno.",
    "Para vaciar la cabeza antes de vaciar la bandeja.", conector="gmail", ejemplo=frase(F["gmail"], "Uno, básico"), tipo="básico")
add("buscar-en-gmail-con-operadores", "Prompt para buscar en Gmail con operadores (from:, has:attachment, after:)", "trabajo",
    "Busca from:[remitente] has:attachment after:[AAAA/MM/DD] y hazme una tabla con [los datos: fecha, importe y si está pagada].",
    "Para encontrar facturas o adjuntos de alguien sin bucear en la bandeja.", conector="gmail", ejemplo=frase(F["gmail"], "Lucía le pide"), tipo="intermedio",
    consejos=["from: es de quién; has:attachment, que lleva adjunto; after:, a partir de qué fecha.", "Comprueba en la tabla dos o tres importes contra el correo original."])
add("del-correo-al-calendario", "Prompt para pasar fechas del correo al calendario (Gmail + Calendar)", "trabajo",
    "Busca en mi correo [qué eventos: las ferias a las que me he apuntado…] y ponlas en mi calendario con un aviso [una semana] antes.",
    "Para que ninguna fecha importante se quede enterrada en un correo.", conector="gmail", ejemplo=frase(F["gmail"], "«Busca en mi correo"), tipo="combo",
    nota="Necesita los conectores de Gmail y Google Calendar a la vez.")
add("que-tengo-esta-semana", "Prompt para ver tu semana y dónde se pisan las citas (conector Calendar)", "trabajo",
    "¿Qué tengo [esta semana] y dónde se me solapan las citas? Dímelo día por día.",
    "Para ver los choques antes de que te pillen.", conector="calendar", ejemplo=frase(F["calendar"], "Uno, básico"), tipo="básico")
add("buscar-huecos-con-condiciones", "Prompt para buscar huecos en la agenda con condiciones", "trabajo",
    "Búscame [nº] huecos de [duración] [la semana que viene], [franja: por la mañana…], que no sea [día], y deja [margen] de margen después de cada [visita o cita].",
    "Para encontrar hueco sin jugar al Tetris con la agenda.", conector="calendar", ejemplo=frase(F["calendar"], "«Búscame"), tipo="intermedio",
    consejos=["Cuantas más condiciones, mejores huecos: duración, franja, días y margen.", "Antes de aceptar, mira si la IA solo propone o crea el evento."])
add("eventos-desde-correos", "Prompt para crear eventos a partir de correos (Calendar + Gmail)", "trabajo",
    "Mira los correos de [quién] sobre [tema] y crea [los eventos] en mi calendario con [los datos que quieras: dirección, hora de llegada…].",
    "Para que el calendario se rellene solo con lo que ya te han escrito.", conector="calendar", ejemplo=frase(F["calendar"], "«Mira los correos"), tipo="combo",
    nota="Necesita los conectores de Google Calendar y Gmail.")
add("encontrar-un-dato-en-tu-drive", "Prompt para encontrar un dato en tu Drive (conector Drive)", "trabajo",
    "Busca en mi Drive el documento con [qué] y dime [el dato concreto].",
    "Para dejar de abrir carpetas «Varios (2)» a ciegas.", conector="drive", ejemplo=frase(F["drive"], "«Busca en mi Drive"), tipo="básico")
add("preguntar-a-varios-documentos", "Prompt para preguntar a varios documentos a la vez y que cite la fuente", "trabajo",
    "Según [documento 1] y [documento 2], ¿[tu pregunta]? Dime en qué documento y apartado lo pone.",
    "Para tener la respuesta y saber de dónde sale.", conector="drive", ejemplo=frase(F["drive"], "Inés le pide"), tipo="intermedio",
    consejos=["Pedir documento y apartado te deja comprobarlo en un minuto.", "Si dos documentos se contradicen, pídele que te lo diga."])
add("cartel-con-datos-de-drive", "Prompt para hacer un cartel con los datos de un documento (Drive + Canva)", "trabajo",
    "Con [los datos: horarios, precios…] del documento de Drive [nombre], prepárame [un cartel / una publicación] para [dónde].",
    "Para pasar de la tabla al cartel sin copiar y pegar.", conector="drive", ejemplo=frase(F["drive"], "«Con los horarios"), tipo="combo",
    nota="Necesita los conectores de Google Drive y Canva.")
add("cartel-desde-cero-en-canva", "Prompt para hacer un cartel desde cero (conector Canva)", "trabajo",
    "Hazme un [cartel vertical] para [dónde]: “[texto principal]”, [colores] y [letra grande].",
    "Para tener un cartel decente sin pelearte con las cajas de texto.", conector="canva", ejemplo=frase(F["canva"], "«Hazme un cartel"), tipo="básico")
add("rellenar-una-plantilla-de-canva", "Prompt para rellenar una plantilla de Canva con tus datos", "trabajo",
    "Rellena mi plantilla “[nombre de la plantilla]” con esta lista: [datos].",
    "Para actualizar precios u horarios sin tocar el diseño.", conector="canva", ejemplo=frase(F["canva"], "Le pide"), tipo="intermedio",
    nota="Comprueba si el autorrelleno de plantillas está disponible en tu plan de Canva; si no, pide «duplica mi diseño y cambia los textos».")
add("publicacion-con-ofertas-de-drive", "Prompt para una publicación de redes con tus ofertas (Drive + Canva)", "trabajo",
    "Lee [las ofertas de esta semana] de mi Drive y haz con ellas una publicación [cuadrada para redes].",
    "Para que la publicación de la semana salga del documento que ya tienes.", conector="canva", ejemplo=frase(F["canva"], "«Lee las ofertas"), tipo="combo",
    nota="Necesita los conectores de Google Drive y Canva.")

CONECTORES = [
    {"id": "gmail", "n": 1, "nombre": "Gmail", "titulo": "Tu bandeja de entrada, por fin bajo control", "youtube_id": "Djp9d161TI4", "video_publico": False, "afiliado": "google-workspace"},
    {"id": "calendar", "n": 2, "nombre": "Google Calendar", "titulo": "Que la agenda no te gane el partido", "youtube_id": "qh8JrDp_A4w", "video_publico": False, "afiliado": "google-workspace"},
    {"id": "drive", "n": 3, "nombre": "Google Drive", "titulo": "Pregúntale a tus propios documentos", "youtube_id": "", "video_publico": False, "afiliado": "google-workspace"},
    {"id": "canva", "n": 4, "nombre": "Canva", "titulo": "Carteles sin pelearte con las cajas de texto", "youtube_id": "", "video_publico": False, "afiliado": None},
]
falta = [p["slug"] for p in P if p["tipo"] != "seguimiento" and not p["ejemplo"] and p["caso"] != 9]
assert not falta, falta
out = RAIZ / "web" / "prompts.json"
tmp = out.with_suffix(".tmp")
tmp.write_text(json.dumps({"estado": "borrador", "nota": "Biblioteca de prompts (IN-01). Borrador sin publicar: no enlazada desde el menú, noindex y fuera del sitemap hasta que Dani la apruebe (IN-20).",
                           "conectores": CONECTORES, "prompts": P}, ensure_ascii=False, indent=1), encoding="utf-8")
os.replace(tmp, out)
print(len(P), "prompts ·", sum(1 for p in P if p["ejemplo"]), "con ejemplo del vídeo")
