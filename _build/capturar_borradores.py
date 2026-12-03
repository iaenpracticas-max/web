# Capturas de revisión de los borradores (biblioteca de prompts y pack). Requiere servir web/ en 127.0.0.1:8797.
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
W = Path(__file__).resolve().parents[1]; OUT = W / "_capturas"; OUT.mkdir(exist_ok=True)
base = "http://127.0.0.1:8797"
def cap(ruta, nombre, ancho, alto=7000):
    out = OUT / nombre; url = base + ruta
    if ancho < 500:
        m = OUT / "_marco.html"
        m.write_text(f'<html><body style="margin:0"><iframe src="{url}" style="border:0;width:{ancho}px;height:{alto}px"></iframe></body></html>', encoding="utf-8")
        url, av = base + "/_capturas/_marco.html", 520
    else: av = ancho
    for _ in range(3):
        p = subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", f"--user-data-dir={tempfile.mkdtemp(prefix='chr_web_')}",
                              "--hide-scrollbars", f"--window-size={av},{alto}", "--force-device-scale-factor=1", "--virtual-time-budget=6000", f"--screenshot={out}", url])
        try: p.wait(timeout=90)
        except subprocess.TimeoutExpired: pass
        finally: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        if out.exists(): break
    im = Image.open(out).convert("RGB").crop((0, 0, ancho, alto))
    caja = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((2, im.height - 2)))).getbbox()
    if caja: im = im.crop((0, 0, ancho, min(im.height, caja[3] + 24)))
    im.save(out, optimize=True); print(nombre, im.size)
for ruta, nombre, ancho in [("/prompts/", "prompts_1366.png", 1366), ("/prompts/correo-con-una-mala-noticia/", "prompt_ficha_1366.png", 1366),
                            ("/prompts/conectores/gmail/", "prompts_gmail_1366.png", 1366), ("/prompts/buscar-en-gmail-con-operadores/", "prompt_conector_1366.png", 1366),
                            ("/pack/", "pack_1366.png", 1366), ("/prompts/correo-con-una-mala-noticia/", "prompt_ficha_movil.png", 390), ("/pack/", "pack_movil.png", 390)]:
    cap(ruta, nombre, ancho)
