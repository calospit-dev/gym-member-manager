from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple

class MemberService:
    @staticmethod
    def get_today() -> datetime:
        now = datetime.now()
        return datetime(now.year, now.month, now.day)

    @classmethod
    def get_abbonamento_status(cls, member: Dict[str, Any]) -> Tuple[str, str, str]:
        """
        Ritorna (status_code, label_testo, badge_color)
        status_code: 'carnet', 'expired', 'expiring', 'valid', 'empty'
        """
        raw_str = member.get("scad_abbonamento_str", "").strip().upper()
        if "INGRESSI" in raw_str:
            return "carnet", raw_str, "purple"
            
        dt = member.get("scad_abbonamento_dt")
        if not dt:
            return "empty", "Nessuna data", "gray"
            
        today = cls.get_today()
        days_diff = (dt - today).days
        date_formatted = dt.strftime("%d/%m/%Y")

        if days_diff < 0:
            return "expired", f"Scaduto il {date_formatted} ({abs(days_diff)} gg fa)", "danger"
        elif days_diff <= 7:
            if days_diff == 0:
                return "expiring", f"Scade OGGI ({date_formatted})", "warning"
            else:
                return "expiring", f"Scade tra {days_diff} gg ({date_formatted})", "warning"
        else:
            return "valid", f"Valido fino al {date_formatted}", "success"

    @classmethod
    def get_certificato_status(cls, member: Dict[str, Any]) -> Tuple[str, str, str]:
        """
        Ritorna (status_code, label_testo, badge_color)
        status_code: 'expired', 'expiring', 'valid', 'waiting', 'empty'
        """
        raw_str = member.get("scad_cert_str", "").strip()
        if "***" in raw_str or "ASPETTA" in raw_str.upper():
            return "waiting", raw_str, "warning"

        dt = member.get("scad_cert_dt")
        if not dt:
            return "empty", "Mancante", "danger"

        today = cls.get_today()
        days_diff = (dt - today).days
        date_formatted = dt.strftime("%d/%m/%Y")

        if days_diff < 0:
            return "expired", f"Scaduto il {date_formatted}", "danger"
        elif days_diff <= 15:
            return "expiring", f"Scade tra {days_diff} gg", "warning"
        else:
            return "valid", f"Valido ({date_formatted})", "success"

    @classmethod
    def get_aics_status(cls, member: Dict[str, Any]) -> Tuple[str, str, str]:
        dt = member.get("scad_aics_dt")
        if not dt:
            return "empty", "Non registrato", "gray"

        today = cls.get_today()
        days_diff = (dt - today).days
        date_formatted = dt.strftime("%d/%m/%Y")

        if days_diff < 0:
            return "expired", f"Scaduto il {date_formatted}", "danger"
        elif days_diff <= 30:
            return "expiring", f"Scade tra {days_diff} gg", "warning"
        else:
            return "valid", f"Valido ({date_formatted})", "info"

    @classmethod
    def is_da_pagare(cls, member: Dict[str, Any]) -> bool:
        note = (member.get("note") or "").upper()
        return "DA PAGARE" in note or "INSOLUTO" in note

    @classmethod
    def compute_kpis(cls, members: List[Dict[str, Any]]) -> Dict[str, Any]:
        totale = len(members)
        sala_pesi = sum(1 for m in members if m.get("macro_area") == "SALA PESI")
        corsi = sum(1 for m in members if m.get("macro_area") == "CORSI")
        
        abb_scaduti = 0
        abb_in_scadenza = 0
        cert_scaduti_mancanti = 0
        aics_in_scadenza = 0
        da_pagare = 0

        for m in members:
            # Abbonamento
            status_abb, _, _ = cls.get_abbonamento_status(m)
            if status_abb == "expired":
                abb_scaduti += 1
            elif status_abb == "expiring":
                abb_in_scadenza += 1

            # Certificato
            status_cert, _, _ = cls.get_certificato_status(m)
            if status_cert in ("expired", "empty"):
                cert_scaduti_mancanti += 1

            # AICS
            status_aics, _, _ = cls.get_aics_status(m)
            if status_aics in ("expired", "expiring"):
                aics_in_scadenza += 1

            # Da Pagare
            if cls.is_da_pagare(m):
                da_pagare += 1

        return {
            "totale": totale,
            "sala_pesi": sala_pesi,
            "corsi": corsi,
            "abb_scaduti": abb_scaduti,
            "abb_in_scadenza": abb_in_scadenza,
            "cert_scaduti_mancanti": cert_scaduti_mancanti,
            "aics_in_scadenza": aics_in_scadenza,
            "da_pagare": da_pagare,
        }

    @classmethod
    def filter_members(
        cls, 
        members: List[Dict[str, Any]], 
        filter_type: str = "Tutti", 
        search_query: str = ""
    ) -> List[Dict[str, Any]]:
        query = search_query.strip().lower()
        results = []

        for m in members:
            # 1. Filtro testuale (Nome, Telefono, Attività, Note)
            if query:
                nome_match = query in m.get("nome", "").lower()
                tel_match = query in m.get("telefono", "").lower()
                att_match = query in m.get("attivita", "").lower()
                note_match = query in m.get("note", "").lower()
                if not (nome_match or tel_match or att_match or note_match):
                    continue

            # 2. Filtro categorie / semafori
            if filter_type == "Tutti":
                results.append(m)
            elif filter_type == "Sala Pesi":
                if m.get("macro_area") == "SALA PESI":
                    results.append(m)
            elif filter_type == "Corsi":
                if m.get("macro_area") == "CORSI":
                    results.append(m)
            elif filter_type == "Scaduti":
                status, _, _ = cls.get_abbonamento_status(m)
                if status == "expired":
                    results.append(m)
            elif filter_type == "In Scadenza (7 gg)":
                status, _, _ = cls.get_abbonamento_status(m)
                if status == "expiring":
                    results.append(m)
            elif filter_type == "Certificati da Rinnovare":
                status, _, _ = cls.get_certificato_status(m)
                if status in ("expired", "empty", "waiting", "expiring"):
                    results.append(m)
            elif filter_type == "AICS in Scadenza":
                status, _, _ = cls.get_aics_status(m)
                if status in ("expired", "expiring"):
                    results.append(m)
            elif filter_type == "Da Pagare":
                if cls.is_da_pagare(m):
                    results.append(m)
            elif filter_type == "Flag P":
                if m.get("p"):
                    results.append(m)
            else:
                results.append(m)

        return results

    @classmethod
    def renew_abbonamento(cls, member: Dict[str, Any], months: int = 1) -> Dict[str, Any]:
        """Aggiunge mesi alla data corrente di scadenza o da oggi se già scaduta."""
        today = cls.get_today()
        base_date = member.get("scad_abbonamento_dt")
        if not base_date or base_date < today:
            base_date = today

        # Calcola nuova data approssimata a 30 giorni per mese
        new_date = base_date + timedelta(days=30 * months)
        member["scad_abbonamento_dt"] = new_date
        member["scad_abbonamento_str"] = new_date.strftime("%d/%m/%Y")
        
        # Rimuove 'DA PAGARE' dalle note se presente
        note = member.get("note", "")
        if "DA PAGARE" in note.upper():
            import re
            cleaned_note = re.sub(r'(?i)\bda\s+pagare\b', '', note).strip()
            member["note"] = cleaned_note
            
        return member
