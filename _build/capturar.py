# Capturas de revisión con Chrome headless (página completa: captura alta y recorte del fondo sobrante).
# Requiere servir web/ en local, p. ej.: python -m http.server 8797 --directory web   (el 8765 lo usa otra aplicación)
# Uso: python web/_build/capturar.py [--puerto 8797] [paginas extra...]   ·   --desborde: solo comprueba scroll horizontal
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
W = Path(__file__).resolve().parents[1]; OUT = W / "_capturas"; OUT.mkdir(exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
args = sys.argv[1:]
PUERTO = int(args[args.index("--puerto") + 1]) if "--puerto" in args else 8797
base = f"http://127.0.0.1:{PUERTO}"

def chrome(extra, timeout=90):
    p = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={tempfile.mkdtemp(prefix='chr_web_')}", "--hide-scrollbars",
                          "--force-device-scale-factor=1", "--virtual-time-budget=6000", *extra], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    try: out, _ = p.communicate(timeout=timeout)
    finally: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    return out

def marco(url, ancho, alto, script=""):
    """Chrome headless no baja de ~500 px de ventana: se maqueta dentro de un iframe del ancho exacto (mismo origen)."""
    w = OUT / "_marco.html"
    w.write_text(f'<html><body style="margin:0"><iframe id="f" src="{url}" style="border:0;width:{ancho}px;height:{alto}px"></iframe>{script}</body></html>', encoding="utf-8")
    return f"{base}/_capturas/_marco.html"

def cap(url, nombre, ancho, alto=9000):
    out = OUT / nombre
    if ancho < 500: url, ancho_v = marco(url, ancho, alto), 520
    else: ancho_v = ancho
    chrome([f"--window-size={ancho_v},{alto}", f"--screenshot={out}", url])
    im = Image.open(out).convert("RGB").crop((0, 0, ancho, alto))
    fondo = Image.new("RGB", im.size, im.getpixel((2, im.height - 2)))
    caja = ImageChops.difference(im, fondo).getbbox()
    if caja: im = im.crop((0, 0, ancho, min(im.height, caja[3] + 24)))
    im.save(out, optimize=True); print(nombre, im.size)

def desborde(url, ancho):
    """Devuelve scrollWidth del documento dentro de un iframe de ese ancho (si > ancho, hay scroll horizontal)."""
    js = ('<script>document.getElementById("f").onload=function(){var d=this.contentDocument.documentElement;'
          'document.body.setAttribute("data-r",JSON.stringify({sw:d.scrollWidth,cw:d.clientWidth}))}</script>')
    dom = chrome([f"--window-size={max(ancho, 520) + 40},1200", "--dump-dom", marco(url, ancho, 1200, js)])
    i = dom.find('data-r="'); return json.loads(dom[i + 8: dom.find('"', i + 8 + 1) + 0].replace("&quot;", '"')) if i >= 0 else None

if "--desborde" in args:
    for pag in ("/", "/niveles.html", "/sobre.html", "/casos/como-escribir-un-correo-con-ia/", "/datos-que-no-pegar-en-una-ia/", "/casos/entender-la-factura-de-la-luz-con-ia/"):
        for a in (390, 768, 1366):
            print(pag, a, desborde(base + pag, a))
    sys.exit()
extra = [x for x in args if not x.startswith("--") and not x.isdigit()]
for url, nombre, ancho in [(base + "/", "home_1920.png", 1920), (base + "/", "home_1366.png", 1366), (base + "/", "home_movil.png", 390),
                           (base + "/casos/como-escribir-un-correo-con-ia/", "caso1_1920.png", 1920)] + [(base + "/" + x, x.replace(".html", "") + "_1920.png", 1920) for x in extra]:
    cap(url, nombre, ancho)
