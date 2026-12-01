import os
import sys
import time
import shutil
import subprocess
import webbrowser
from threading import Thread
import server
from server import FitDeskHandler, ThreadingHTTPServer

PORT = 48900

def find_browser():
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("msedge")
    ]
    for p in edge_paths:
        if p and os.path.exists(p):
            return p

    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("chrome")
    ]
    for p in chrome_paths:
        if p and os.path.exists(p):
            return p

    return None

def open_ui():
    url = f"http://127.0.0.1:{PORT}"
    # Attende che il server risponda prima di aprire Edge/Browser
    import urllib.request
    for _ in range(50):
        try:
            with urllib.request.urlopen(f"{url}/api/system", timeout=0.5) as r:
                if r.status == 200:
                    break
        except Exception:
            time.sleep(0.1)

    browser_exe = find_browser()
    if browser_exe:
        # App mode a schermo intero nativo (senza barra URL o schede)
        cmd = [browser_exe, f"--app={url}", "--start-fullscreen", "--window-size=1440,900"]
        subprocess.Popen(cmd)
    else:
        webbrowser.open(url)

def main():
    # --- Calos Software Hub: Controllo Licenza, Kill-Switch Remoto & OTA Gatekeeper ---
    try:
        from csh_updater import CSHUpdater
        updater = CSHUpdater(
            app_key="enjoy",
            current_version="2.2.2",
            license_key=""
        )
        check_res = updater.check_license_and_updates()
        # a) KILL-SWITCH REMOTO
        updater.verify_and_enforce_kill_switch(check_res)
        # b) CONTROLLO AGGIORNAMENTI (GATEKEEPER PAGAMENTI)
        updater.handle_updates_gatekeeper(check_res)
    except Exception as e:
        print(f"CSH Updater Notice: {e}")

    # Avvia l'apertura della finestra in un thread
    ui_thread = Thread(target=open_ui, daemon=True)
    ui_thread.start()

    # Il server principale rimane in ascolto nel thread principale
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), FitDeskHandler)
    server.server_instance = httpd
    httpd.serve_forever()

if __name__ == "__main__":
    main()
