import os
import sys
import shutil
import json
import hashlib
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Tuple
import openpyxl

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

def find_excel_file():
    candidates = [
        os.getcwd(),
        APP_DIR,
        os.path.dirname(APP_DIR),
        os.path.dirname(os.path.dirname(APP_DIR)),
        os.path.dirname(os.path.dirname(os.path.dirname(APP_DIR))),
    ]
    for c in candidates:
        candidate_file = os.path.join(c, "REGISTRO SOCI.xlsx")
        if os.path.exists(candidate_file):
            return os.path.abspath(candidate_file)
    # Default fallback
    return os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(APP_DIR)), "REGISTRO SOCI.xlsx"))

EXCEL_FILE = find_excel_file()
BACKUP_DIR = os.path.join(APP_DIR, "backup")
DATA_DIR = os.path.join(APP_DIR, "gym_data")
CACHE_FILE = os.path.join(DATA_DIR, "cache_soci.json")
OPERATORS_FILE = os.path.join(DATA_DIR, "operators.json")
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_log.json")
PRICING_FILE = os.path.join(DATA_DIR, "pricing.json")
ACTIVITIES_FILE = os.path.join(DATA_DIR, "activities.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HOLIDAY_ROLLBACK_FILE = os.path.join(DATA_DIR, "last_holiday_rollback.json")

EXCEL_COLUMNS = [
    "COGNOME - NOME", "EURO", "P", "ATTIVITA'", "NOTE",
    "T-SHIRT", "SCAD. ABBONAMENTO", "SCAD. AICS", "SCAD. CERT. M", "NUMERI TELEFONO"
]

def hash_pwd(pwd: str) -> str:
    return hashlib.sha256(pwd.encode("utf-8")).hexdigest() if pwd else ""

class FitDeskEngine:
    def __init__(self):
        self.excel_file = EXCEL_FILE
        self.file_path = EXCEL_FILE
        os.makedirs(BACKUP_DIR, exist_ok=True)
        os.makedirs(DATA_DIR, exist_ok=True)
        self._ensure_auth_files()

    def _ensure_auth_files(self):
        if not os.path.exists(OPERATORS_FILE):
            default_ops = [
                {"name": "Admin", "role": "admin", "requires_password": True, "password_hash": hash_pwd("admin")},
                {"name": "Segreteria 01", "role": "secretary", "requires_password": False, "password_hash": ""},
                {"name": "Segreteria 02", "role": "secretary", "requires_password": False, "password_hash": ""},
                {"name": "Segreteria 03", "role": "secretary", "requires_password": False, "password_hash": ""},
            ]
            with open(OPERATORS_FILE, "w", encoding="utf-8") as f:
                json.dump(default_ops, f, indent=2)

        if not os.path.exists(AUDIT_LOG_FILE):
            with open(AUDIT_LOG_FILE, "w", encoding="utf-8") as f:
                json.dump([], f)

    def create_backup(self) -> str:
        if not os.path.exists(EXCEL_FILE):
            return ""
        now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUP_DIR, f"REGISTRO_SOCI_BACKUP_{now_str}.xlsx")
        try:
            shutil.copy2(EXCEL_FILE, backup_path)
            # Mantieni ultimi 50 backup
            backups = sorted([os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR) if f.endswith(".xlsx")])
            if len(backups) > 50:
                for old in backups[:-50]:
                    try: os.remove(old)
                    except Exception: pass
            return backup_path
        except Exception:
            return ""

    def _parse_date(self, val: Any) -> Tuple[Any, str]:
        if val is None:
            return None, ""
        if isinstance(val, (datetime, date)):
            d = val if isinstance(val, datetime) else datetime(val.year, val.month, val.day)
            return d, d.strftime("%d/%m/%Y")
        s = str(val).strip()
        if not s:
            return None, ""
        for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                parsed = datetime.strptime(s, fmt)
                return parsed, parsed.strftime("%d/%m/%Y")
            except ValueError:
                pass
        return None, s

    def _enrich_member_status(self, m: Dict[str, Any]) -> Dict[str, Any]:
        """Aggiunge calcoli semafori, badge e stato accesso check-in."""
        today = datetime.now().date()

        # Abbonamento e Carnet
        raw_abb = (m.get("scad_abbonamento_str") or "").strip().upper()
        if "INGRESSI" in raw_abb:
            import re
            match = re.search(r'(\d+)', raw_abb)
            rem = int(match.group(1)) if match else 0
            m["carnet_remaining"] = rem
            m["carnet_total"] = max(rem, 12)
            if rem > 0:
                m["status_abb"] = "carnet"
                m["label_abb"] = f"🎟️ {rem} Ingressi"
                m["color_abb"] = "purple"
            else:
                m["status_abb"] = "carnet_empty"
                m["label_abb"] = "🎟️ Carnet Esaurito"
                m["color_abb"] = "danger"
        elif m.get("scad_abbonamento_dt"):
            dt_obj = m["scad_abbonamento_dt"]
            d_date = dt_obj.date() if isinstance(dt_obj, datetime) else dt_obj
            diff = (d_date - today).days
            m["days_abb"] = diff
            date_str = d_date.strftime("%d/%m/%Y")
            if diff < 0:
                m["status_abb"] = "expired"
                m["label_abb"] = f"Scaduto il {date_str}"
                m["color_abb"] = "danger"
            elif diff <= 7:
                m["status_abb"] = "expiring"
                m["label_abb"] = f"Scade tra {diff} gg ({date_str})"
                m["color_abb"] = "warning"
            else:
                m["status_abb"] = "valid"
                m["label_abb"] = f"Valido fino al {date_str}"
                m["color_abb"] = "success"
        else:
            m["status_abb"] = "none"
            m["label_abb"] = "Nessuna data"
            m["color_abb"] = "gray"

        # Certificato
        raw_cert = (m.get("scad_cert_str") or "").strip()
        if "***" in raw_cert or "ASPETTA" in raw_cert.upper():
            m["status_cert"] = "waiting"
            m["label_cert"] = raw_cert
            m["color_cert"] = "warning"
        elif m.get("scad_cert_dt"):
            dt_obj = m["scad_cert_dt"]
            d_date = dt_obj.date() if isinstance(dt_obj, datetime) else dt_obj
            diff = (d_date - today).days
            date_str = d_date.strftime("%d/%m/%Y")
            if diff < 0:
                m["status_cert"] = "expired"
                m["label_cert"] = f"Scaduto il {date_str}"
                m["color_cert"] = "danger"
            elif diff <= 15:
                m["status_cert"] = "expiring"
                m["label_cert"] = f"Scade tra {diff} gg"
                m["color_cert"] = "warning"
            else:
                m["status_cert"] = "valid"
                m["label_cert"] = f"Valido ({date_str})"
                m["color_cert"] = "success"
        else:
            m["status_cert"] = "empty"
            m["label_cert"] = "Mancante"
            m["color_cert"] = "danger"

        # AICS
        if m.get("scad_aics_dt"):
            dt_obj = m["scad_aics_dt"]
            d_date = dt_obj.date() if isinstance(dt_obj, datetime) else dt_obj
            diff = (d_date - today).days
            date_str = d_date.strftime("%d/%m/%Y")
            if diff < 0:
                m["status_aics"] = "expired"
                m["label_aics"] = f"Scaduto ({date_str})"
                m["color_aics"] = "danger"
            elif diff <= 30:
                m["status_aics"] = "expiring"
                m["label_aics"] = f"Scade tra {diff} gg"
                m["color_aics"] = "warning"
            else:
                m["status_aics"] = "valid"
                m["label_aics"] = f"Valido ({date_str})"
                m["color_aics"] = "info"
        else:
            m["status_aics"] = "empty"
            m["label_aics"] = "Non registrato"
            m["color_aics"] = "gray"

        # Note e Insoluti
        note_upper = (m.get("note") or "").upper()
        m["is_da_pagare"] = ("DA PAGARE" in note_upper or "INSOLUTO" in note_upper)

        # Macro Area
        att = (m.get("attivita") or "").strip().upper()
        m["macro_area"] = "CORSI" if att and att not in ["SALA", "PESI", "SALA PESI", "OPEN"] else "SALA PESI"

        # T-Shirt
        raw_ts = (m.get("t_shirt") or m.get("tshirt") or "").strip()
        m["t_shirt"] = raw_ts
        m["tshirt"] = raw_ts
        raw_ts_up = raw_ts.upper()
        if raw_ts_up.startswith("SI"):
            m["tshirt_status"] = "delivered"
            m["tshirt_label"] = raw_ts
            m["tshirt_color"] = "purple"
        else:
            m["tshirt_status"] = "pending"
            m["tshirt_label"] = "Da dare"
            m["tshirt_color"] = "gray"

        # Check-in Status complessivo
        if m["is_da_pagare"]:
            m["checkin_status"] = "BLOCKED"
            m["checkin_msg"] = "ACCESSO BLOCCATO: Quota o Insoluto DA PAGARE!"
        elif m["status_abb"] == "expired":
            m["checkin_status"] = "BLOCKED"
            m["checkin_msg"] = f"ACCESSO BLOCCATO: Abbonamento Scaduto ({m.get('label_abb', '')})!"
        elif m["status_abb"] == "carnet_empty":
            m["checkin_status"] = "BLOCKED"
            m["checkin_msg"] = "ACCESSO BLOCCATO: Carnet Ingressi Esaurito (0 rimasti)!"
        elif m["status_cert"] in ["expired", "waiting", "empty"]:
            m["checkin_status"] = "WARNING"
            m["checkin_msg"] = "ATTENZIONE: Visita Medica da Rinnovare (Ingresso Consentito)"
        elif m["status_abb"] == "expiring":
            m["checkin_status"] = "WARNING"
            m["checkin_msg"] = "ACCESSO CONSENTITO (Abbonamento in scadenza entro 7 giorni)"
        elif m["status_abb"] == "carnet":
            m["checkin_status"] = "ALLOWED"
            m["checkin_msg"] = f"INGRESSO AUTORIZZATO: Carnet ({m.get('carnet_remaining', 0)} ingressi rimasti)"
        else:
            m["checkin_status"] = "ALLOWED"
            m["checkin_msg"] = "INGRESSO AUTORIZZATO: Socio in Regola!"

        return m

    def load_members(self, force_reload: bool = False) -> List[Dict[str, Any]]:
        # Prova cache se valida
        if not force_reload and os.path.exists(CACHE_FILE) and os.path.exists(EXCEL_FILE):
            try:
                if os.path.getmtime(CACHE_FILE) >= os.path.getmtime(EXCEL_FILE):
                    with open(CACHE_FILE, "r", encoding="utf-8") as f:
                        cached = json.load(f)
                    members = []
                    for d in cached:
                        # Ricostruisci datetime
                        for k in ["scad_abbonamento_dt", "scad_aics_dt", "scad_cert_dt"]:
                            if d.get(k):
                                try: d[k] = datetime.strptime(d[k], "%Y-%m-%d")
                                except Exception: d[k] = None
                        members.append(self._enrich_member_status(d))
                    return members
            except Exception:
                pass

        if not os.path.exists(EXCEL_FILE):
            return []

        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        ws = wb.active
        members = []

        for r in range(2, ws.max_row + 1):
            nome = ws.cell(r, 1).value
            if not nome or not str(nome).strip():
                continue

            euro_val = ws.cell(r, 2).value
            euro_str = str(int(float(euro_val))) if euro_val is not None and str(euro_val).replace('.','',1).isdigit() else (str(euro_val).strip() if euro_val else "")

            p_val = ws.cell(r, 3).value
            p_flag = True if p_val and str(p_val).strip().upper() == "P" else False

            att_val = ws.cell(r, 4).value
            attivita = str(att_val).strip() if att_val else ""

            note_val = ws.cell(r, 5).value
            note = str(note_val).strip() if note_val else ""

            tshirt_val = ws.cell(r, 6).value
            tshirt = f"SI {tshirt_val.strftime('%d/%m/%Y')}" if isinstance(tshirt_val, (datetime, date)) else (str(tshirt_val).strip() if tshirt_val else "")

            scad_abb_obj, scad_abb_str = self._parse_date(ws.cell(r, 7).value)
            scad_aics_obj, scad_aics_str = self._parse_date(ws.cell(r, 8).value)
            scad_cert_obj, scad_cert_str = self._parse_date(ws.cell(r, 9).value)

            tel_val = ws.cell(r, 10).value
            tel = str(tel_val).strip() if tel_val is not None else ""

            m = {
                "id": r - 1,
                "nome": str(nome).strip().upper(),
                "euro": euro_str,
                "p": p_flag,
                "attivita": attivita,
                "note": note,
                "tshirt": tshirt,
                "scad_abbonamento_dt": scad_abb_obj,
                "scad_abbonamento_str": scad_abb_str,
                "scad_aics_dt": scad_aics_obj,
                "scad_aics_str": scad_aics_str,
                "scad_cert_dt": scad_cert_obj,
                "scad_cert_str": scad_cert_str,
                "telefono": tel,
            }
            members.append(self._enrich_member_status(m))

        self._save_cache(members)
        return members

    def _save_cache(self, members: List[Dict[str, Any]]):
        serializable = []
        for m in members:
            d = dict(m)
            for k in ["scad_abbonamento_dt", "scad_aics_dt", "scad_cert_dt"]:
                val = d.get(k)
                d[k] = val.strftime("%Y-%m-%d") if isinstance(val, (datetime, date)) else None
            serializable.append(d)
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable, f, ensure_ascii=False)

    def save_all(self, members: List[Dict[str, Any]]) -> Tuple[bool, str]:
        # Salva subito cache
        self._save_cache(members)
        self.create_backup()

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Foglio1"

        header_fill = openpyxl.styles.PatternFill(start_color="1A1C22", end_color="1A1C22", fill_type="solid")
        header_font = openpyxl.styles.Font(name="Segoe UI", size=11, bold=True, color="D4AF37")
        header_align = openpyxl.styles.Alignment(horizontal="center", vertical="center", wrap_text=True)

        for col_idx, col_name in enumerate(EXCEL_COLUMNS, start=1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_align

        ws.row_dimensions[1].height = 28

        for r_idx, m in enumerate(members, start=2):
            ws.cell(row=r_idx, column=1, value=m.get("nome", "").strip().upper())
            
            euro_val = m.get("euro", "")
            if str(euro_val).strip():
                try: ws.cell(row=r_idx, column=2, value=int(float(euro_val)))
                except ValueError: ws.cell(row=r_idx, column=2, value=str(euro_val).strip())
            else:
                ws.cell(row=r_idx, column=2, value=None)

            ws.cell(row=r_idx, column=3, value="P" if m.get("p") else None)
            att = m.get("attivita", "").strip().upper()
            ws.cell(row=r_idx, column=4, value=att if att else None)
            note = m.get("note", "").strip()
            ws.cell(row=r_idx, column=5, value=note if note else None)
            tshirt = (m.get("t_shirt") or m.get("tshirt") or "").strip()
            ws.cell(row=r_idx, column=6, value=tshirt if tshirt else None)

            # Abbonamento
            dt_abb = m.get("scad_abbonamento_dt")
            str_abb = m.get("scad_abbonamento_str", "").strip()
            cell_abb = ws.cell(row=r_idx, column=7)
            if dt_abb:
                cell_abb.value = datetime(dt_abb.year, dt_abb.month, dt_abb.day)
                cell_abb.number_format = 'dd/mm/yyyy'
            elif str_abb: cell_abb.value = str_abb
            else: cell_abb.value = None

            # AICS
            dt_aics = m.get("scad_aics_dt")
            str_aics = m.get("scad_aics_str", "").strip()
            cell_aics = ws.cell(row=r_idx, column=8)
            if dt_aics:
                cell_aics.value = datetime(dt_aics.year, dt_aics.month, dt_aics.day)
                cell_aics.number_format = 'dd/mm/yyyy'
            elif str_aics: cell_aics.value = str_aics
            else: cell_aics.value = None

            # Certificato
            dt_cert = m.get("scad_cert_dt")
            str_cert = m.get("scad_cert_str", "").strip()
            cell_cert = ws.cell(row=r_idx, column=9)
            if dt_cert:
                cell_cert.value = datetime(dt_cert.year, dt_cert.month, dt_cert.day)
                cell_cert.number_format = 'dd/mm/yyyy'
            elif str_cert: cell_cert.value = str_cert
            else: cell_cert.value = None

            tel = m.get("telefono", "").strip()
            cell_tel = ws.cell(row=r_idx, column=10)
            if tel.isdigit(): cell_tel.value = int(tel)
            elif tel: cell_tel.value = tel
            else: cell_tel.value = None

        col_widths = {1: 30, 2: 12, 3: 8, 4: 18, 5: 35, 6: 18, 7: 20, 8: 18, 9: 20, 10: 20}
        for col_idx, width in col_widths.items():
            ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = width

        try:
            wb.save(EXCEL_FILE)
            return True, "Sincronizzato con successo sul file Excel!"
        except PermissionError:
            return False, "File REGISTRO SOCI.xlsx aperto in Excel. Chiudi il file e riprova."
        except Exception as e:
            return False, str(e)

    def compute_kpis(self, members: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "totale": len(members),
            "abb_scaduti": sum(1 for m in members if m.get("status_abb") == "expired"),
            "abb_in_scadenza": sum(1 for m in members if m.get("status_abb") == "expiring"),
            "cert_scaduti_mancanti": sum(1 for m in members if m.get("status_cert") in ["expired", "empty", "waiting"]),
            "aics_in_scadenza": sum(1 for m in members if m.get("status_aics") in ["expired", "expiring"]),
            "da_pagare": sum(1 for m in members if m.get("is_da_pagare")),
            "sala_pesi": sum(1 for m in members if m.get("macro_area") == "SALA PESI"),
            "corsi": sum(1 for m in members if m.get("macro_area") == "CORSI"),
        }

    # --- Audit Log & Operatori ---
    def log_action(self, operator: str, action: str, details: str):
        try:
            logs = json.load(open(AUDIT_LOG_FILE, "r", encoding="utf-8"))
        except Exception: logs = []
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": operator,
            "action": action,
            "details": details
        }
        logs.insert(0, entry)
        if len(logs) > 500: logs = logs[:500]
        json.dump(logs, open(AUDIT_LOG_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    def get_audit_log(self, limit=100):
        try: return json.load(open(AUDIT_LOG_FILE, "r", encoding="utf-8"))[:limit]
        except Exception: return []

    def get_operators(self):
        try: return json.load(open(OPERATORS_FILE, "r", encoding="utf-8"))
        except Exception: return []

    # --- Listino Prezzi & Piani Abbonamento ---
    def get_pricing(self) -> Dict[str, Any]:
        if not os.path.exists(PRICING_FILE):
            default_pricing = {
                "sala_pesi": [
                    {"id": "sp_1m", "name": "Mensile (1 Mese)", "months": 1, "price": 45},
                    {"id": "sp_3m", "name": "Trimestrale (3 Mesi)", "months": 3, "price": 105},
                    {"id": "sp_6m", "name": "Semestrale (6 Mesi)", "months": 6, "price": 180},
                    {"id": "sp_12m", "name": "Annuale (12 Mesi)", "months": 12, "price": 300},
                    {"id": "sp_carnet_12", "name": "Carnet 12 Ingressi", "months": 3, "is_carnet": True, "entrances": 12, "price": 60},
                    {"id": "sp_carnet_6", "name": "Carnet 6 Ingressi", "months": 2, "is_carnet": True, "entrances": 6, "price": 40},
                    {"id": "sp_singola", "name": "Lezione Singola", "months": 0, "price": 7},
                    {"id": "sp_prova", "name": "Lezione Prova", "months": 0, "price": 7},
                    {"id": "sp_fam_12m", "name": "Annuale Famiglia (max 4)", "months": 12, "price": 300},
                    {"id": "sp_fam_6m", "name": "Semestrale Famiglia (max 3)", "months": 6, "price": 180}
                ],
                "corsi": [
                    {"id": "cr_1m", "name": "1 Mese Corsi", "months": 1, "price": 40},
                    {"id": "cr_2m", "name": "2 Mesi Corsi", "months": 2, "price": 70},
                    {"id": "cr_carnet_12", "name": "Carnet 12 Lezioni", "months": 3, "is_carnet": True, "entrances": 12, "price": 75},
                    {"id": "cr_singola", "name": "Lezione Singola Corsi", "months": 0, "price": 7}
                ],
                "quote_extra": [
                    {"id": "q_iscrizione", "name": "Iscrizione Tesseramento (Cert. Medico Obbl.)", "price": 25}
                ]
            }
            with open(PRICING_FILE, "w", encoding="utf-8") as f:
                json.dump(default_pricing, f, indent=2, ensure_ascii=False)
            return default_pricing
        try:
            with open(PRICING_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_pricing(self, pricing_data: Dict[str, Any], operator="Admin") -> bool:
        try:
            with open(PRICING_FILE, "w", encoding="utf-8") as f:
                json.dump(pricing_data, f, indent=2, ensure_ascii=False)
            self.log_action(operator, "Aggiornamento Listino Prezzi", "Modificati i prezzi o i piani abbonamento")
            return True
        except Exception:
            return False

    # --- Corsi & Istruttori ---
    def get_activities(self) -> Dict[str, Any]:
        if not os.path.exists(ACTIVITIES_FILE):
            default_act = {
                "activities": [
                    {"id": "act_1", "name": "SALA PESI", "instructor": "Staff Sala Pesi", "schedule": "Lun-Ven 09:00-22:00 | Sab 09:30-18:00", "color": "gold"},
                    {"id": "act_2", "name": "POSTURALE", "instructor": "Istruttore Posturale", "schedule": "Mar - Gio 09:30 / 10:30 / 11:30", "color": "purple"},
                    {"id": "act_3", "name": "WORKOUT FEMMINILE", "instructor": "Istruttore Workout Femminile", "schedule": "Mar - Gio 19:30 / 20:30", "color": "purple"},
                    {"id": "act_4", "name": "FUNCTIONAL TRAINING", "instructor": "Istruttore Functional Training", "schedule": "Corsi pomeridiani / serali", "color": "warning"},
                    {"id": "act_5", "name": "STEP", "instructor": "Istruttore Step", "schedule": "Su prenotazione", "color": "info"}
                ],
                "instructors": [
                    {"id": "inst_1", "name": "Staff Sala Pesi", "phone": "", "notes": "Assistenza sala (Lun-Ven fino alle 21:30, Sabato fino alle 17:30)"},
                    {"id": "inst_2", "name": "Istruttore Posturale", "phone": "", "notes": "Corsi Posturale & Schiena (Mar-Gio)"},
                    {"id": "inst_3", "name": "Istruttore Workout Femminile", "phone": "", "notes": "Corsi Workout & Tonificazione (Mar-Gio)"},
                    {"id": "inst_4", "name": "Istruttore Functional Training", "phone": "", "notes": "Allenamento Funzionale"}
                ]
            }
            with open(ACTIVITIES_FILE, "w", encoding="utf-8") as f:
                json.dump(default_act, f, indent=2, ensure_ascii=False)
            return default_act
        try:
            with open(ACTIVITIES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_activities(self, activities_data: Dict[str, Any], operator="Admin") -> bool:
        try:
            with open(ACTIVITIES_FILE, "w", encoding="utf-8") as f:
                json.dump(activities_data, f, indent=2, ensure_ascii=False)
            self.log_action(operator, "Aggiornamento Corsi & Istruttori", "Modificate le attività o il personale istruttori")
            return True
        except Exception:
            return False

    # --- Stagione Sportiva & Scadenze ---
    def get_settings(self) -> Dict[str, Any]:
        if not os.path.exists(SETTINGS_FILE):
            default_settings = {
                "season_mode": "SEPTEMBER_AUGUST",
                "season_label": "Stagione Sportiva A.S.D. (Settembre - Agosto)",
                "season_start_month": 9,
                "season_end_month": 8,
                "season_end_day": 31,
                "current_season": "2026/2027",
                "season_expiry_date": "31/08/2027",
                "auto_aics_end_of_season": True,
                "annual_plan_type": "END_OF_SEASON"
            }
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(default_settings, f, indent=2, ensure_ascii=False)
            return default_settings
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_settings(self, settings_data: Dict[str, Any], operator="Admin") -> bool:
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(settings_data, f, indent=2, ensure_ascii=False)
            self.log_action(operator, "Modifica Impostazioni Stagione", f"Impostata modalità: {settings_data.get('season_label', 'Personalizzata')}")
            return True
        except Exception:
            return False

    # --- Azioni Rapide a 1 Click ---
    def toggle_tshirt(self, member_id: int, members: List[Dict[str, Any]], operator: str = "Segreteria 01") -> Tuple[bool, str, Dict[str, Any]]:
        for m in members:
            if m.get("id") == member_id:
                curr_status = m.get("tshirt_status", "pending")
                if curr_status == "delivered":
                    m["t_shirt"] = ""
                    m["tshirt"] = ""
                    self._enrich_member_status(m)
                    msg = f"Consegna maglietta annullata per {m.get('nome')}"
                else:
                    today_str = datetime.now().strftime("%d/%m/%Y")
                    new_ts = f"SI {today_str}"
                    m["t_shirt"] = new_ts
                    m["tshirt"] = new_ts
                    self._enrich_member_status(m)
                    msg = f"Maglietta consegnata ({today_str}) a {m.get('nome')}"

                self.save_all(members)
                self.log_action(operator, "Aggiornamento T-Shirt", msg)
                return True, msg, m
        return False, "Socio non trovato", {}

    def deduct_carnet(self, member_id: int, members: List[Dict[str, Any]], operator: str = "Segreteria 01") -> Tuple[bool, str, Dict[str, Any]]:
        for m in members:
            if m.get("id") == member_id:
                raw = (m.get("scad_abbonamento_str") or "").strip()
                import re
                match = re.search(r'(\d+)', raw)
                if not match:
                    return False, "Nessun conteggio ingressi valido trovato", m

                curr = int(match.group(1))
                if curr <= 0:
                    return False, "Carnet già esaurito (0 ingressi)", m

                new_val = curr - 1
                m["scad_abbonamento_str"] = f"{new_val} INGRESSI"
                self._enrich_member_status(m)
                self.save_all(members)
                self.log_action(operator, "Scalo Ingresso Carnet", f"Scalato 1 ingresso a {m.get('nome')}. Rimanenti: {new_val}")
                return True, f"Ingresso registrato! Rimanenti: {new_val}", m
        return False, "Socio non trovato", {}

    # --- Chiusura Straordinaria & Proroga Ferie di Massa ---
    def apply_mass_holiday_extension(self, days: int, reason: str, target_macro: str, members: List[Dict[str, Any]], operator: str = "Segreteria 01") -> Tuple[bool, str, int]:
        if days <= 0:
            return False, "Numero di giorni non valido", 0

        backup_file = self.create_backup()
        snapshot = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "days": days,
            "reason": reason,
            "target_macro": target_macro,
            "backup_file": backup_file,
            "modified_members": []
        }

        updated_count = 0
        tag = f"[{reason.strip().upper()} +{days}gg]"

        for m in members:
            if m.get("status_abb") in ["carnet", "carnet_empty"]:
                continue

            macro = m.get("macro_area", "SALA PESI")
            if target_macro != "ALL" and macro != target_macro:
                continue

            dt_curr = m.get("scad_abbonamento_dt")
            if not dt_curr:
                continue

            notes = m.get("note", "") or ""
            if tag.upper() in notes.upper() or f"[{reason.strip().upper()}" in notes.upper():
                continue

            old_str = m.get("scad_abbonamento_str", "")
            new_dt = dt_curr + timedelta(days=days)
            new_str = new_dt.strftime("%d/%m/%Y")

            snapshot["modified_members"].append({
                "id": m.get("id"),
                "nome": m.get("nome"),
                "old_dt": dt_curr.isoformat(),
                "old_str": old_str,
                "old_notes": notes
            })

            m["scad_abbonamento_dt"] = new_dt
            m["scad_abbonamento_str"] = new_str
            m["note"] = (notes + " " + tag).strip()
            self._enrich_member_status(m)
            updated_count += 1

        with open(HOLIDAY_ROLLBACK_FILE, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2, default=str)

        self.save_all(members)
        self.log_action(operator, "Proroga Ferie di Massa", f"Estesi {updated_count} abbonamenti di +{days} giorni ({reason})")
        return True, f"Proroga applicata con successo a {updated_count} soci attivi!", updated_count

    def rollback_last_holiday(self, members: List[Dict[str, Any]], operator: str = "Admin") -> Tuple[bool, str]:
        if not os.path.exists(HOLIDAY_ROLLBACK_FILE):
            return False, "Nessuna proroga da annullare in archivio."
        try:
            snapshot = json.load(open(HOLIDAY_ROLLBACK_FILE, "r", encoding="utf-8"))
            mod_list = snapshot.get("modified_members", [])
            if not mod_list:
                return False, "Nessun socio registrato nell'ultima proroga."

            mem_map = {m.get("id"): m for m in members}
            count = 0
            for item in mod_list:
                mid = item.get("id")
                if mid in mem_map:
                    m = mem_map[mid]
                    old_dt_str = item.get("old_dt")
                    m["scad_abbonamento_dt"] = datetime.fromisoformat(old_dt_str) if old_dt_str else None
                    m["scad_abbonamento_str"] = item.get("old_str", "")
                    m["note"] = item.get("old_notes", "")
                    self._enrich_member_status(m)
                    count += 1

            self.save_all(members)
            os.remove(HOLIDAY_ROLLBACK_FILE)
            self.log_action(operator, "Rollback Proroga Ferie", f"Annullata proroga di massa per {count} soci")
            return True, f"Proroga annullata con successo per {count} soci. Dati ripristinati!", count
        except Exception as e:
            return False, f"Errore durante l'annullamento: {str(e)}", 0

    # --- Statistiche & Business Intelligence ---
    def compute_analytics(self, members: List[Dict[str, Any]]) -> Dict[str, Any]:
        total = len(members)
        active = sum(1 for m in members if m.get("status_abb") in ["valid", "expiring", "carnet"])
        expired = sum(1 for m in members if m.get("status_abb") in ["expired", "carnet_empty"])
        unpaid = [m for m in members if m.get("is_da_pagare")]
        unpaid_count = len(unpaid)
        unpaid_euro = sum(float(m.get("euro") or 0) for m in unpaid if str(m.get("euro", "")).replace(".", "").isdigit())

        sp_count = sum(1 for m in members if m.get("macro_area") == "SALA PESI")
        cr_count = sum(1 for m in members if m.get("macro_area") == "CORSI")

        activities_breakdown = {}
        for m in members:
            att = (m.get("attivita") or "SALA PESI").strip().upper()
            if not att or att in ["PESI", "OPEN"]: att = "SALA PESI"
            activities_breakdown[att] = activities_breakdown.get(att, 0) + 1

        months_distribution = {}
        for m in members:
            dt = m.get("scad_abbonamento_dt")
            if dt:
                m_key = dt.strftime("%Y-%m")
                months_distribution[m_key] = months_distribution.get(m_key, 0) + 1

        sorted_months = sorted(months_distribution.items())[-12:]

        return {
            "total": total,
            "active": active,
            "expired": expired,
            "retention_rate": round((active / total * 100) if total else 0, 1),
            "unpaid_count": unpaid_count,
            "unpaid_euro": unpaid_euro,
            "sala_pesi_count": sp_count,
            "corsi_count": cr_count,
            "sala_pesi_pct": round((sp_count / total * 100) if total else 0, 1),
            "corsi_pct": round((cr_count / total * 100) if total else 0, 1),
            "activities_breakdown": activities_breakdown,
            "monthly_expirations": dict(sorted_months),
            "medical_valid": sum(1 for m in members if m.get("status_cert") == "valid"),
            "medical_expiring": sum(1 for m in members if m.get("status_cert") == "expiring"),
            "medical_expired": sum(1 for m in members if m.get("status_cert") == "expired"),
            "medical_missing": sum(1 for m in members if m.get("status_cert") in ["empty", "waiting"]),
        }
