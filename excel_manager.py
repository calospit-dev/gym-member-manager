import os
import shutil
import json
import threading
import openpyxl
from datetime import datetime, date
from typing import List, Dict, Any, Tuple
from config import EXCEL_FILE, BACKUP_DIR, DATA_DIR, EXCEL_COLUMNS

CACHE_FILE = os.path.join(DATA_DIR, "cache_soci.json")

class ExcelManager:
    def __init__(self, file_path: str = EXCEL_FILE, backup_dir: str = BACKUP_DIR):
        self.file_path = file_path
        self.backup_dir = backup_dir
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(DATA_DIR, exist_ok=True)
        self._save_lock = threading.Lock()

    def create_backup(self) -> str:
        """Crea una copia di sicurezza timestamped del file Excel."""
        if not os.path.exists(self.file_path):
            return ""
        now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"REGISTRO_SOCI_BACKUP_{now_str}.xlsx"
        backup_path = os.path.join(self.backup_dir, backup_filename)
        try:
            shutil.copy2(self.file_path, backup_path)
            # Mantieni gli ultimi 50 backup
            backups = sorted([
                os.path.join(self.backup_dir, f) 
                for f in os.listdir(self.backup_dir) 
                if f.startswith("REGISTRO_SOCI_BACKUP_") and f.endswith(".xlsx")
            ])
            if len(backups) > 50:
                for old in backups[:-50]:
                    try:
                        os.remove(old)
                    except Exception:
                        pass
            return backup_path
        except Exception as e:
            print(f"Errore nella creazione del backup: {e}")
            return ""

    def parse_date_value(self, val: Any) -> Tuple[Any, str]:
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

    def _serialize_member_for_cache(self, m: Dict[str, Any]) -> Dict[str, Any]:
        """Converte date in stringhe isoformat per il salvataggio in cache JSON."""
        d = dict(m)
        for k in ["scad_abbonamento_dt", "scad_aics_dt", "scad_cert_dt"]:
            val = d.get(k)
            if val and isinstance(val, (datetime, date)):
                d[k] = val.strftime("%Y-%m-%d")
            else:
                d[k] = None
        return d

    def _deserialize_member_from_cache(self, d: Dict[str, Any]) -> Dict[str, Any]:
        """Ricostruisce gli oggetti datetime a partire dalle date salvate in cache JSON."""
        m = dict(d)
        for k in ["scad_abbonamento_dt", "scad_aics_dt", "scad_cert_dt"]:
            val = m.get(k)
            if val and isinstance(val, str):
                try:
                    m[k] = datetime.strptime(val, "%Y-%m-%d")
                except ValueError:
                    m[k] = None
            else:
                m[k] = None
        return m

    def _save_cache(self, members: List[Dict[str, Any]]):
        try:
            serialized = [self._serialize_member_for_cache(m) for m in members]
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(serialized, f, ensure_ascii=False)
        except Exception as e:
            print(f"Errore salvataggio cache: {e}")

    def load_members(self, force_reload: bool = False) -> List[Dict[str, Any]]:
        """
        Carica i soci ad altissima velocità.
        Se la cache JSON è presente e non è più vecchia del file Excel, carica in 10ms.
        """
        excel_exists = os.path.exists(self.file_path)
        cache_exists = os.path.exists(CACHE_FILE)

        if not force_reload and cache_exists and excel_exists:
            try:
                excel_mtime = os.path.getmtime(self.file_path)
                cache_mtime = os.path.getmtime(CACHE_FILE)
                if cache_mtime >= excel_mtime:
                    with open(CACHE_FILE, "r", encoding="utf-8") as f:
                        cached_data = json.load(f)
                    return [self._deserialize_member_from_cache(d) for d in cached_data]
            except Exception as e:
                print(f"Cache miss o errore lettura cache: {e}")

        # Se la cache non è valida o force_reload=True, leggi da Excel
        if not excel_exists:
            return []

        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        ws = wb.active
        
        members = []
        for r in range(2, ws.max_row + 1):
            nome = ws.cell(r, 1).value
            if nome is None or str(nome).strip() == "":
                continue
                
            nome_str = str(nome).strip()
            
            euro_val = ws.cell(r, 2).value
            euro_str = ""
            if euro_val is not None:
                try:
                    euro_str = str(int(float(euro_val)))
                except Exception:
                    euro_str = str(euro_val).strip()

            p_val = ws.cell(r, 3).value
            p_flag = True if p_val and str(p_val).strip().upper() == "P" else False

            att_val = ws.cell(r, 4).value
            attivita = str(att_val).strip() if att_val else ""

            if not attivita or attivita.upper() in ["SALA", "PESI", "SALA PESI", "OPEN"]:
                macro_area = "SALA PESI"
            else:
                macro_area = "CORSI"

            note_val = ws.cell(r, 5).value
            note = str(note_val).strip() if note_val else ""

            tshirt_val = ws.cell(r, 6).value
            if isinstance(tshirt_val, (datetime, date)):
                tshirt = f"SI {tshirt_val.strftime('%d/%m/%Y')}"
            else:
                tshirt = str(tshirt_val).strip() if tshirt_val else ""

            scad_abb_obj, scad_abb_str = self.parse_date_value(ws.cell(r, 7).value)
            scad_aics_obj, scad_aics_str = self.parse_date_value(ws.cell(r, 8).value)
            scad_cert_obj, scad_cert_str = self.parse_date_value(ws.cell(r, 9).value)

            tel_val = ws.cell(r, 10).value
            tel = str(tel_val).strip() if tel_val is not None else ""

            member = {
                "row_index": r,
                "nome": nome_str,
                "euro": euro_str,
                "p": p_flag,
                "attivita": attivita,
                "macro_area": macro_area,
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
            members.append(member)

        # Salva subito la cache per le prossime aperture istantanee
        self._save_cache(members)
        return members

    def save_all_members(self, members: List[Dict[str, Any]]) -> Tuple[bool, str]:
        """
        Salva istantaneamente in cache locale (0ms percepiti) e scrive su Excel.
        """
        # 1. Salva subito in cache locale
        self._save_cache(members)

        # 2. Crea Backup di sicurezza prima di sovrascrivere Excel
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
                try:
                    ws.cell(row=r_idx, column=2, value=int(float(euro_val)))
                except ValueError:
                    ws.cell(row=r_idx, column=2, value=str(euro_val).strip())
            else:
                ws.cell(row=r_idx, column=2, value=None)

            ws.cell(row=r_idx, column=3, value="P" if m.get("p") else None)

            att = m.get("attivita", "").strip().upper()
            ws.cell(row=r_idx, column=4, value=att if att else None)

            note = m.get("note", "").strip()
            ws.cell(row=r_idx, column=5, value=note if note else None)

            tshirt = m.get("tshirt", "").strip()
            ws.cell(row=r_idx, column=6, value=tshirt if tshirt else None)

            dt_abb = m.get("scad_abbonamento_dt")
            str_abb = m.get("scad_abbonamento_str", "").strip()
            cell_abb = ws.cell(row=r_idx, column=7)
            if dt_abb:
                cell_abb.value = datetime(dt_abb.year, dt_abb.month, dt_abb.day)
                cell_abb.number_format = 'dd/mm/yyyy'
            elif str_abb:
                cell_abb.value = str_abb
            else:
                cell_abb.value = None

            dt_aics = m.get("scad_aics_dt")
            str_aics = m.get("scad_aics_str", "").strip()
            cell_aics = ws.cell(row=r_idx, column=8)
            if dt_aics:
                cell_aics.value = datetime(dt_aics.year, dt_aics.month, dt_aics.day)
                cell_aics.number_format = 'dd/mm/yyyy'
            elif str_aics:
                cell_aics.value = str_aics
            else:
                cell_aics.value = None

            dt_cert = m.get("scad_cert_dt")
            str_cert = m.get("scad_cert_str", "").strip()
            cell_cert = ws.cell(row=r_idx, column=9)
            if dt_cert:
                cell_cert.value = datetime(dt_cert.year, dt_cert.month, dt_cert.day)
                cell_cert.number_format = 'dd/mm/yyyy'
            elif str_cert:
                cell_cert.value = str_cert
            else:
                cell_cert.value = None

            tel = m.get("telefono", "").strip()
            cell_tel = ws.cell(row=r_idx, column=10)
            if tel.isdigit():
                cell_tel.value = int(tel)
            elif tel:
                cell_tel.value = tel
            else:
                cell_tel.value = None

        column_widths = {
            1: 30, 2: 12, 3: 8, 4: 18, 5: 35, 6: 18, 7: 20, 8: 18, 9: 20, 10: 20
        }
        for col_idx, width in column_widths.items():
            col_letter = openpyxl.utils.get_column_letter(col_idx)
            ws.column_dimensions[col_letter].width = width

        try:
            wb.save(self.file_path)
            return True, "Sincronizzato con successo sul file Excel!"
        except PermissionError:
            return False, "ATTENZIONE: Il file 'REGISTRO SOCI.xlsx' è aperto in Microsoft Excel.\nChiudi Excel per consentire la sincronizzazione."
        except Exception as e:
            return False, f"Errore durante il salvataggio: {str(e)}"
