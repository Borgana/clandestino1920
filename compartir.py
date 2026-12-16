#!/usr/bin/env python3
r"""
compartir.py — deja la demo accesible por internet para que otra persona la use.

Arranca el panel (si no está ya) y un túnel de Cloudflare, y te da un enlace
https://...trycloudflare.com que puedes pasar por WhatsApp o correo. Quien lo
abra puede generar carruseles de verdad: el trabajo se hace en tu ordenador.

    .\.venv\Scripts\python.exe compartir.py

Para parar: Ctrl+C en esta ventana (se cierran el túnel y el panel).
"""

from __future__ import annotations

import re
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
PY = ROOT / ".venv" / "Scripts" / "python.exe"
CF = ROOT / "tools" / "cloudflared.exe"
PUERTO = 5000


def ip_local() -> str:
    """IP de este equipo en la red local (para el plan B del aula)."""
    import socket
    try:
        salida = subprocess.run(["ipconfig"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=8).stdout
    except Exception:
        return ""
    candidatas = []
    for linea in salida.splitlines():
        if "IPv4" in linea:
            trozo = linea.split(":")[-1].strip()
            if trozo and not trozo.startswith("169.254") and not trozo.startswith("127."):
                candidatas.append(trozo)
    return candidatas[0] if candidatas else ""

def panel_vivo() -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PUERTO}/", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def main() -> int:
    if not CF.exists():
        print("Falta tools/cloudflared.exe. Descárgalo de")
        print("https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe")
        return 1

    proceso_panel = None
    if panel_vivo():
        print("El panel ya estaba abierto en el puerto 5000.")
    else:
        print("Abriendo el panel…")
        proceso_panel = subprocess.Popen(
            [str(PY), "app.py", "--port", str(PUERTO), "--no-browser"],
            cwd=str(ROOT),
        )
        for _ in range(40):
            time.sleep(1)
            if panel_vivo():
                break
        else:
            print("El panel no ha arrancado. Prueba a abrirlo a mano.")
            return 1

    print("Abriendo el túnel…")
    # http2 por TCP en vez de QUIC por UDP: las wifis de los centros bloquean
    # el UDP y el túnel se queda "conectado" pero sin pasar tráfico
    tunnel = subprocess.Popen(
        [str(CF), "tunnel", "--url", f"http://127.0.0.1:{PUERTO}", "--no-autoupdate",
         "--protocol", "http2", "--edge-ip-version", "4"],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    url = None
    arranque = time.time()
    ultimas: list[str] = []

    def leer() -> None:
        nonlocal url
        for linea in tunnel.stdout or []:
            if url is None:
                m = re.search(r"(https://[a-z0-9-]+\.trycloudflare\.com)", linea)
                if m:
                    url = m.group(1)
                    print("\n" + "=" * 62)
                    print(f"  ENLACE PARA COMPARTIR:  {url}")
                    print("  (paneles: /  ·  agentes: /agentes  ·  carta: /agentes.html)")
                    print("=" * 62)
                    ip = ip_local()
                    if ip:
                        print(f"  PLAN B (misma wifi, sin túnel):  http://{ip}:{PUERTO}/")
                    print()
            ultimas.append(linea.rstrip())
            del ultimas[:-40]
            if "429" in linea or "Tunnelstore" in linea:
                print("Cloudflare no deja crear el túnel ahora mismo (límite temporal).")
                ip = ip_local()
                if ip:
                    print(f"Usa el plan B: que abran http://{ip}:{PUERTO}/ en la misma wifi.")
                print("O espera unos minutos y vuelve a ejecutar esto.")

    threading.Thread(target=leer, daemon=True).start()

    try:
        while tunnel.poll() is None:
            time.sleep(1)
            if url is None and time.time() - arranque > 90:
                print("El túnel no ha dado enlace. Comprueba la conexión.")
                break
    except KeyboardInterrupt:
        pass
    finally:
        tunnel.terminate()
        if url is None:
            print("El túnel se ha cerrado sin dar enlace. Últimas líneas:")
            for l in ultimas[-8:]:
                print("  ", l)
        if proceso_panel:
            print("Cerrando el panel…")
            proceso_panel.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
