import os
import sys
import json
import urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timedelta
import threading

from engine import FitDeskEngine

engine = FitDeskEngine()
members_cache = []
server_instance = None

def reload_data(force_excel=False):
    global members_cache
    members_cache = engine.load_members(force_reload=force_excel)
    return members_cache

reload_data(force_excel=False)

def resolve_static_dir():
    candidates = []
    # 1. Se compilato con PyInstaller
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        candidates.append(os.path.join(exe_dir, "static"))
        candidates.append(os.path.join(exe_dir, "_internal", "static"))
        meipass = getattr(sys, "_MEIPASS", "")
        if meipass:
            candidates.append(os.path.join(meipass, "static"))
            candidates.append(meipass)

    # 2. Cartella del sorgente Python
    file_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(file_dir, "static"))
    candidates.append(os.path.join(os.path.dirname(file_dir), "static"))
    candidates.append(os.path.join(file_dir, "_internal", "static"))
    candidates.append(os.path.join(os.getcwd(), "static"))

    for c in candidates:
        if c and os.path.isdir(c) and os.path.exists(os.path.join(c, "index.html")):
            return os.path.abspath(c)

    return os.path.abspath(os.path.join(file_dir, "static"))

STATIC_DIR = resolve_static_dir()

class FitDeskHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, data, status=200):
        body = json.dumps(data, default=str, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_static(self, file_path, content_type):
        if not os.path.exists(file_path):
            self.send_error(404, f"File Not Found: {os.path.basename(file_path)}")
            return
        with open(file_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = urllib.parse.unquote(parsed.path)

        if path in ["/", "/index.html"]:
            idx = os.path.join(STATIC_DIR, "index.html")
            if not os.path.exists(idx):
                idx = os.path.join(resolve_static_dir(), "index.html")
            self._send_static(idx, "text/html; charset=utf-8")
            return

        if path.startswith("/static/"):
            fname = path[len("/static/"):].lstrip("/\\")
            fpath = os.path.join(STATIC_DIR, fname)
            if not os.path.exists(fpath):
                # Prova anche nella cartella dei loghi principali
                if hasattr(engine, "file_path") and engine.file_path:
                    candidate_root = os.path.join(os.path.dirname(engine.file_path), fname)
                    if os.path.exists(candidate_root):
                        fpath = candidate_root
            fl = fname.lower()
            if fl.endswith((".jpeg", ".jpg")):
                ctype = "image/jpeg"
            elif fl.endswith(".png"):
                ctype = "image/png"
            elif fl.endswith(".ico"):
                ctype = "image/x-icon"
            elif fl.endswith(".webp"):
                ctype = "image/webp"
            elif fl.endswith(".svg"):
                ctype = "image/svg+xml"
            else:
                ctype = "application/octet-stream"
            self._send_static(fpath, ctype)
            return

        if path == "/api/data":
            kpis = engine.compute_kpis(members_cache)
            ops = engine.get_operators()
            pricing = engine.get_pricing()
            activities = engine.get_activities()
            settings = engine.get_settings()
            self._send_json({
                "success": True,
                "kpis": kpis,
                "members": members_cache,
                "operators": ops,
                "pricing": pricing,
                "activities": activities,
                "settings": settings
            })
            return

        if path == "/api/settings":
            self._send_json({"success": True, "settings": engine.get_settings()})
            return

        if path == "/api/kpis":
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": True, "kpis": kpis})
            return

        if path == "/api/analytics":
            analytics = engine.compute_analytics(members_cache)
            self._send_json({"success": True, "analytics": analytics})
            return

        if path == "/api/pricing":
            self._send_json({"success": True, "pricing": engine.get_pricing()})
            return

        if path == "/api/activities":
            self._send_json({"success": True, "activities": engine.get_activities()})
            return

        if path == "/api/audit":
            logs = engine.get_audit_log(150)
            self._send_json({"success": True, "audit": logs})
            return

        if path == "/api/system":
            try:
                import psutil
                process = psutil.Process(os.getpid())
                ram_mb = round(process.memory_info().rss / (1024 * 1024), 1)
            except Exception:
                ram_mb = 26.5
            self._send_json({
                "success": True,
                "ram_mb": ram_mb,
                "excel_file": engine.file_path,
                "total_members": len(members_cache),
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
            return

        self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try: payload = json.loads(raw_body)
        except Exception: payload = {}

        if path == "/api/shutdown":
            self._send_json({"success": True})
            def do_exit():
                import time
                time.sleep(0.5)
                if server_instance:
                    server_instance.shutdown()
                os._exit(0)
            threading.Thread(target=do_exit).start()
            return

        if path == "/api/member/save":
            operator = payload.get("operator", "Segreteria 01")
            member_data = payload.get("member", {})
            member_id = member_data.get("id")

            for key in ["scad_abbonamento", "scad_aics", "scad_cert"]:
                d_str = member_data.get(f"{key}_str", "")
                dt_obj = None
                if d_str:
                    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
                        try:
                            dt_obj = datetime.strptime(d_str.strip(), fmt)
                            break
                        except ValueError:
                            pass
                member_data[f"{key}_dt"] = dt_obj

            # Auto-imposta scadenza AICS a fine stagione per i nuovi soci se non indicata
            if not member_id and not member_data.get("scad_aics_str"):
                settings = engine.get_settings()
                if settings.get("auto_aics_end_of_season", True):
                    season_exp = settings.get("season_expiry_date", "31/08/2027")
                    member_data["scad_aics_str"] = season_exp
                    try:
                        member_data["scad_aics_dt"] = datetime.strptime(season_exp, "%d/%m/%Y")
                    except Exception:
                        pass

            global members_cache
            if member_id:
                found = False
                for idx, m in enumerate(members_cache):
                    if m.get("id") == member_id:
                        m.update(member_data)
                        members_cache[idx] = engine._enrich_member_status(m)
                        found = True
                        break
                if not found:
                    members_cache.insert(0, engine._enrich_member_status(member_data))
                engine.log_action(operator, "Modifica Socio", f"Aggiornati dati di {member_data.get('nome')}")
            else:
                max_id = max([m.get("id", 0) for m in members_cache] + [0])
                member_data["id"] = max_id + 1
                enriched = engine._enrich_member_status(member_data)
                members_cache.insert(0, enriched)
                engine.log_action(operator, "Nuovo Socio", f"Iscrizione socio {member_data.get('nome')}")

            ok, msg = engine.save_all(members_cache)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/member/renew":
            operator = payload.get("operator", "Segreteria 01")
            member_id = payload.get("id")
            months = int(payload.get("months", 1))
            price = payload.get("price")
            custom_date = payload.get("custom_date")
            reason = payload.get("reason", "").strip()
            is_carnet = payload.get("is_carnet", False)
            entrances = int(payload.get("entrances", 12))

            for idx, m in enumerate(members_cache):
                if m.get("id") == member_id:
                    old_str = m.get("scad_abbonamento_str", "")
                    if is_carnet:
                        m["scad_abbonamento_str"] = f"{entrances} INGRESSI"
                        m["scad_abbonamento_dt"] = None
                    elif custom_date:
                        try:
                            dt_obj = datetime.strptime(custom_date.strip(), "%d/%m/%Y")
                            m["scad_abbonamento_dt"] = dt_obj
                            m["scad_abbonamento_str"] = custom_date.strip()
                        except ValueError:
                            pass
                    else:
                        today = datetime.now()
                        settings = engine.get_settings()
                        if months == 12 and settings.get("annual_plan_type") == "END_OF_SEASON":
                            season_exp = settings.get("season_expiry_date", "31/08/2027")
                            try:
                                dt_obj = datetime.strptime(season_exp.strip(), "%d/%m/%Y")
                                m["scad_abbonamento_dt"] = dt_obj
                                m["scad_abbonamento_str"] = season_exp.strip()
                            except ValueError:
                                new_date = today + timedelta(days=365)
                                m["scad_abbonamento_dt"] = new_date
                                m["scad_abbonamento_str"] = new_date.strftime("%d/%m/%Y")
                        else:
                            base_date = m.get("scad_abbonamento_dt")
                            if not base_date or base_date < today:
                                base_date = today
                            new_date = base_date + timedelta(days=30 * months)
                            m["scad_abbonamento_dt"] = new_date
                            m["scad_abbonamento_str"] = new_date.strftime("%d/%m/%Y")

                    if price is not None and str(price).strip():
                        m["euro"] = str(price).strip()

                    import re
                    m["note"] = re.sub(r'(?i)\bda\s+pagare\b', '', m.get("note", "")).strip()
                    if reason:
                        m["note"] = (m.get("note", "") + f" [{reason}]").strip()

                    members_cache[idx] = engine._enrich_member_status(m)
                    details = f"Rinnovato {m.get('nome')}: da '{old_str}' a '{m.get('scad_abbonamento_str')}'"
                    if reason: details += f" (Motivo: {reason})"
                    engine.log_action(operator, "Rinnovo Abbonamento", details)
                    break

            ok, msg = engine.save_all(members_cache)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/member/toggle_tshirt":
            operator = payload.get("operator", "Segreteria 01")
            member_id = payload.get("id")
            ok, msg, m = engine.toggle_tshirt(member_id, members_cache, operator)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "member": m, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/member/deduct_carnet":
            operator = payload.get("operator", "Segreteria 01")
            member_id = payload.get("id")
            ok, msg, m = engine.deduct_carnet(member_id, members_cache, operator)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "member": m, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/pricing/save":
            operator = payload.get("operator", "Admin")
            pricing_data = payload.get("pricing", {})
            ok = engine.save_pricing(pricing_data, operator)
            self._send_json({"success": ok, "pricing": engine.get_pricing()})
            return

        if path == "/api/activities/save":
            operator = payload.get("operator", "Admin")
            activities_data = payload.get("activities", {})
            ok = engine.save_activities(activities_data, operator)
            self._send_json({"success": ok, "activities": engine.get_activities()})
            return

        if path == "/api/settings/save":
            operator = payload.get("operator", "Admin")
            settings_data = payload.get("settings", {})
            ok = engine.save_settings(settings_data, operator)
            self._send_json({"success": ok, "settings": engine.get_settings()})
            return

        if path == "/api/holidays/apply":
            operator = payload.get("operator", "Segreteria 01")
            days = int(payload.get("days", 14))
            reason = payload.get("reason", "Ferie")
            macro = payload.get("macro", "ALL")
            ok, msg, count = engine.apply_mass_holiday_extension(days, reason, macro, members_cache, operator)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "count": count, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/holidays/rollback":
            operator = payload.get("operator", "Admin")
            ok, msg, count = engine.rollback_last_holiday(members_cache, operator)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "count": count, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/member/delete":
            operator = payload.get("operator", "Segreteria 01")
            member_id = payload.get("id")

            del_name = ""
            for m in list(members_cache):
                if m.get("id") == member_id:
                    del_name = m.get("nome")
                    members_cache.remove(m)
                    break

            engine.log_action(operator, "Eliminazione", f"Eliminato socio {del_name}")
            ok, msg = engine.save_all(members_cache)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": ok, "message": msg, "kpis": kpis, "members": members_cache})
            return

        if path == "/api/reload_excel":
            reload_data(force_excel=True)
            kpis = engine.compute_kpis(members_cache)
            self._send_json({"success": True, "kpis": kpis, "members": members_cache})
            return

        self.send_error(404, "Not Found")

def start_server(port=48900):
    global server_instance
    server_instance = ThreadingHTTPServer(("127.0.0.1", port), FitDeskHandler)
    server_instance.serve_forever()

if __name__ == "__main__":
    start_server()
