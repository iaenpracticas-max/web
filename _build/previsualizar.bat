@echo off
rem Vista previa local de la web (borradores incluidos). Abre http://127.0.0.1:8797/prompts/ en el navegador.
rem Cierra esta ventana para parar el servidor. No publica nada.
cd /d "%~dp0.."
start "" "http://127.0.0.1:8797/prompts/"
python -m http.server 8797 --bind 127.0.0.1
