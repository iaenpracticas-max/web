# Capturas de revisión con Chrome headless (página completa: captura alta y recorte del fondo sobrante).
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
W = Path(__file__).resolve().parents[1]; OUT = W / "_capturas"; OUT.mkdir(exist_ok=True)
def cap(url, nombre, ancho, alto=9000):
    out = OUT / nombre
    if ancho < 500:   # Chrome headless no baja de ~500 px de ventana: se maqueta dentro de un iframe del ancho exacto
        w = OUT / "_movil.html"
        w.write_text(f'<html><body style="margin:0"><iframe src="{url}" style="border:0;width:{ancho}px;height:{alto}px"></iframe></body></html>', encoding="utf-8")
        url, ancho_v = w.as_uri(), 520
    else:
        ancho_v = ancho
    p = subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", f"--user-data-dir={tempfile.mkdtemp(prefix='chr_web_')}",
                          "--hide-scrollbars", f"--window-size={ancho_v},{alto}", "--force-device-scale-factor=1", "--virtual-time-budget=6000", f"--screenshot={out}", url])
    try: p.wait(timeout=90)
    finally: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    im = Image.open(out).convert("RGB").crop((0, 0, ancho, alto))
    fondo = Image.new("RGB", im.size, im.getpixel((2, im.height - 2)))
    caja = ImageChops.difference(im, fondo).getbbox()
    if caja: im = im.crop((0, 0, ancho, min(im.height, caja[3] + 24)))
    im.save(out, optimize=True); print(nombre, im.size)
base = "http://127.0.0.1:8797"
for url, nombre, ancho in [(base + "/", "home_desktop.png", 1440), (base + "/", "home_movil.png", 390),
                           (base + "/casos/como-escribir-un-correo-con-ia/", "caso1_desktop.png", 1440)] + [(base + "/" + x, x.replace(".html", "") + "_desktop.png", 1440) for x in sys.argv[1:]]:
    cap(url, nombre, ancho)
