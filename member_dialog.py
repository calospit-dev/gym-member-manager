import customtkinter as ctk
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Callable
from config import THEME
from member_service import MemberService

class MemberDialog(ctk.CTkToplevel):
    def __init__(
        self, 
        parent, 
        member: Optional[Dict[str, Any]] = None, 
        on_save: Optional[Callable[[Dict[str, Any]], None]] = None
    ):
        super().__init__(parent)
        self.member = member or {}
        self.is_edit = bool(member)
        self.on_save = on_save

        self.title("Modifica Socio" if self.is_edit else "Nuovo Socio Gym Manager")
        self.geometry("820x680")
        self.resizable(False, False)
        self.configure(fg_color=THEME["bg_main"])
        
        # Rendere modale
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._populate_data()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=THEME["card_bg"], height=65, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_text = "MODIFICA SCHEDA SOCIO" if self.is_edit else "ISCRIZIONE NUOVO SOCIO"
        lbl_title = ctk.CTkLabel(
            header, 
            text=f"📋  {title_text}", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_title.pack(side="left", padx=25, pady=15)

        # Body Scrollable Frame
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=25, pady=15)

        # 2-Column Grid
        col_left = ctk.CTkFrame(body, fg_color=THEME["card_bg"], corner_radius=10)
        col_left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        col_right = ctk.CTkFrame(body, fg_color=THEME["card_bg"], corner_radius=10)
        col_right.pack(side="right", fill="both", expand=True, padx=(10, 0))

        # === COLONNA SINISTRA: Anagrafica & Corsi ===
        lbl_sec1 = ctk.CTkLabel(
            col_left, 
            text="ANAGRAFICA & ATTIVITÀ", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_sec1.pack(anchor="w", padx=15, pady=(15, 10))

        # Cognome e Nome
        self._create_field_label(col_left, "Cognome e Nome:")
        self.entry_nome = ctk.CTkEntry(col_left, placeholder_text="ES. ROSSI MARIO", height=35)
        self.entry_nome.pack(fill="x", padx=15, pady=(0, 10))

        # Telefono
        self._create_field_label(col_left, "Numero di Telefono:")
        self.entry_tel = ctk.CTkEntry(col_left, placeholder_text="ES. 327/1234567", height=35)
        self.entry_tel.pack(fill="x", padx=15, pady=(0, 10))

        # Quota Euro
        self._create_field_label(col_left, "Quota Abbonamento (€):")
        self.entry_euro = ctk.CTkEntry(col_left, placeholder_text="ES. 40 o 70", height=35)
        self.entry_euro.pack(fill="x", padx=15, pady=(0, 10))

        # Macro Area / Attività
        self._create_field_label(col_left, "Attività / Corso:")
        self.combo_attivita = ctk.CTkComboBox(
            col_left,
            values=["SALA PESI", "POSTURALE", "STEP", "FUNCTIONAL"],
            height=35
        )
        self.combo_attivita.pack(fill="x", padx=15, pady=(0, 10))

        # Flag P
        self.var_p = ctk.BooleanVar(value=False)
        self.chk_p = ctk.CTkCheckBox(
            col_left, 
            text="Spunta 'P' (Riservato corso / Turno)", 
            variable=self.var_p,
            checkbox_height=20,
            checkbox_width=20,
            fg_color=THEME["gold"],
            hover_color=THEME["gold_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold")
        )
        self.chk_p.pack(anchor="w", padx=15, pady=(10, 15))

        # T-Shirt Enjoy
        self._create_field_label(col_left, "Maglietta Gym Manager:")
        tshirt_frame = ctk.CTkFrame(col_left, fg_color="transparent")
        tshirt_frame.pack(fill="x", padx=15, pady=(0, 15))

        self.entry_tshirt = ctk.CTkEntry(tshirt_frame, placeholder_text="SI [DATA] o vuoto", height=35)
        self.entry_tshirt.pack(side="left", fill="x", expand=True, padx=(0, 8))

        btn_tshirt_today = ctk.CTkButton(
            tshirt_frame, 
            text="Oggi", 
            width=65, 
            height=35,
            fg_color=THEME["purple"],
            hover_color=THEME["purple_bg"],
            command=self._set_tshirt_today
        )
        btn_tshirt_today.pack(side="right")


        # === COLONNA DESTRA: Scadenze & Note ===
        lbl_sec2 = ctk.CTkLabel(
            col_right, 
            text="SCADENZE & STATO", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_sec2.pack(anchor="w", padx=15, pady=(15, 10))

        # Scadenza Abbonamento
        self._create_field_label(col_right, "Scadenza Abbonamento (GG/MM/AAAA):")
        abb_frame = ctk.CTkFrame(col_right, fg_color="transparent")
        abb_frame.pack(fill="x", padx=15, pady=(0, 5))

        self.entry_scad_abb = ctk.CTkEntry(abb_frame, placeholder_text="GG/MM/AAAA", height=35)
        self.entry_scad_abb.pack(fill="x")

        # Bottoni rapidi Abbonamento
        btn_row_abb = ctk.CTkFrame(col_right, fg_color="transparent")
        btn_row_abb.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkButton(btn_row_abb, text="+1 Mese", width=65, height=26, fg_color=THEME["card_subtle"], command=lambda: self._add_months_to_abb(1)).pack(side="left", padx=(0, 4))
        ctk.CTkButton(btn_row_abb, text="+3 Mesi", width=65, height=26, fg_color=THEME["card_subtle"], command=lambda: self._add_months_to_abb(3)).pack(side="left", padx=4)
        ctk.CTkButton(btn_row_abb, text="+1 Anno", width=65, height=26, fg_color=THEME["card_subtle"], command=lambda: self._add_months_to_abb(12)).pack(side="left", padx=4)
        ctk.CTkButton(btn_row_abb, text="12 Ingr.", width=65, height=26, fg_color=THEME["purple"], command=lambda: self.entry_scad_abb.delete(0, "end") or self.entry_scad_abb.insert(0, "12 INGRESSI")).pack(side="left", padx=4)

        # Scadenza Certificato Medico
        self._create_field_label(col_right, "Scadenza Certificato Medico:")
        cert_frame = ctk.CTkFrame(col_right, fg_color="transparent")
        cert_frame.pack(fill="x", padx=15, pady=(0, 5))

        self.entry_scad_cert = ctk.CTkEntry(cert_frame, placeholder_text="GG/MM/AAAA", height=35)
        self.entry_scad_cert.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            cert_frame, 
            text="+1 Anno", 
            width=70, 
            height=35,
            fg_color=THEME["card_subtle"],
            command=self._set_cert_1_year
        ).pack(side="right")

        # Scadenza AICS
        self._create_field_label(col_right, "Scadenza Tesseramento AICS:")
        aics_frame = ctk.CTkFrame(col_right, fg_color="transparent")
        aics_frame.pack(fill="x", padx=15, pady=(0, 5))

        self.entry_scad_aics = ctk.CTkEntry(aics_frame, placeholder_text="GG/MM/AAAA", height=35)
        self.entry_scad_aics.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            aics_frame, 
            text="+1 Anno", 
            width=70, 
            height=35,
            fg_color=THEME["card_subtle"],
            command=self._set_aics_1_year
        ).pack(side="right")

        # Note
        self._create_field_label(col_right, "Note:")
        self.entry_note = ctk.CTkEntry(col_right, placeholder_text="Note contabili o accordi...", height=35)
        self.entry_note.pack(fill="x", padx=15, pady=(0, 5))

        # Tag rapidi per le note
        btn_row_note = ctk.CTkFrame(col_right, fg_color="transparent")
        btn_row_note.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkButton(btn_row_note, text="+ DA PAGARE", width=85, height=26, fg_color=THEME["danger"], command=lambda: self._append_note("DA PAGARE")).pack(side="left", padx=(0, 4))
        ctk.CTkButton(btn_row_note, text="+ PAGATO", width=80, height=26, fg_color=THEME["success"], command=lambda: self._replace_da_pagare()).pack(side="left", padx=4)
        ctk.CTkButton(btn_row_note, text="+ FERIE AGO", width=85, height=26, fg_color=THEME["card_subtle"], command=lambda: self._append_note("ALL FERIE AGOSTO")).pack(side="left", padx=4)

        # Footer Buttons
        footer = ctk.CTkFrame(self, fg_color=THEME["card_bg"], height=65, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        btn_save = ctk.CTkButton(
            footer, 
            text="💾  SALVA E SINCRONIZZA EXCEL", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=THEME["gold"],
            hover_color=THEME["gold_hover"],
            text_color="#121316",
            width=260,
            height=40,
            command=self._on_confirm
        )
        btn_save.pack(side="right", padx=25, pady=12)

        btn_cancel = ctk.CTkButton(
            footer, 
            text="Annulla", 
            fg_color="transparent",
            hover_color=THEME["card_subtle"],
            border_width=1,
            border_color=THEME["border"],
            width=100,
            height=40,
            command=self.destroy
        )
        btn_cancel.pack(side="right", padx=10, pady=12)

    def _create_field_label(self, parent, text: str):
        lbl = ctk.CTkLabel(
            parent, 
            text=text, 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        lbl.pack(anchor="w", padx=15, pady=(4, 2))

    def _populate_data(self):
        if not self.is_edit:
            self.combo_attivita.set("SALA PESI")
            return

        self.entry_nome.insert(0, self.member.get("nome", ""))
        self.entry_tel.insert(0, self.member.get("telefono", ""))
        self.entry_euro.insert(0, str(self.member.get("euro", "")))
        
        att = self.member.get("attivita", "").strip().upper()
        if not att:
            self.combo_attivita.set("SALA PESI")
        else:
            self.combo_attivita.set(att)

        self.var_p.set(bool(self.member.get("p", False)))
        self.entry_tshirt.insert(0, self.member.get("tshirt", ""))

        self.entry_scad_abb.insert(0, self.member.get("scad_abbonamento_str", ""))
        self.entry_scad_cert.insert(0, self.member.get("scad_cert_str", ""))
        self.entry_scad_aics.insert(0, self.member.get("scad_aics_str", ""))
        self.entry_note.insert(0, self.member.get("note", ""))

    def _set_tshirt_today(self):
        today_str = datetime.now().strftime("%d/%m/%Y")
        self.entry_tshirt.delete(0, "end")
        self.entry_tshirt.insert(0, f"SI {today_str}")

    def _add_months_to_abb(self, months: int):
        cur_text = self.entry_scad_abb.get().strip()
        base_date = datetime.now()
        if cur_text:
            for fmt in ("%d/%m/%Y", "%d/%m/%y"):
                try:
                    d = datetime.strptime(cur_text, fmt)
                    if d > base_date:
                        base_date = d
                    break
                except ValueError:
                    pass
        new_date = base_date + timedelta(days=30 * months)
        self.entry_scad_abb.delete(0, "end")
        self.entry_scad_abb.insert(0, new_date.strftime("%d/%m/%Y"))

    def _set_cert_1_year(self):
        one_year = datetime.now() + timedelta(days=365)
        self.entry_scad_cert.delete(0, "end")
        self.entry_scad_cert.insert(0, one_year.strftime("%d/%m/%Y"))

    def _set_aics_1_year(self):
        one_year = datetime.now() + timedelta(days=365)
        self.entry_scad_aics.delete(0, "end")
        self.entry_scad_aics.insert(0, one_year.strftime("%d/%m/%Y"))

    def _append_note(self, tag: str):
        cur = self.entry_note.get().strip()
        if not cur:
            self.entry_note.insert(0, tag)
        elif tag not in cur.upper():
            self.entry_note.delete(0, "end")
            self.entry_note.insert(0, f"{cur} - {tag}")

    def _replace_da_pagare(self):
        cur = self.entry_note.get().strip()
        import re
        cleaned = re.sub(r'(?i)\bda\s+pagare\b', '', cur).strip()
        self.entry_note.delete(0, "end")
        self.entry_note.insert(0, cleaned)

    def _parse_date_or_str(self, text: str):
        t = text.strip()
        if not t:
            return None, ""
        for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(t, fmt)
                return dt, dt.strftime("%d/%m/%Y")
            except ValueError:
                pass
        return None, t

    def _on_confirm(self):
        nome = self.entry_nome.get().strip().upper()
        if not nome:
            self.entry_nome.configure(border_color=THEME["danger"])
            return

        att_selected = self.combo_attivita.get().strip().upper()
        if att_selected in ("SALA PESI", "OPEN"):
            attivita = ""
            macro_area = "SALA PESI"
        else:
            attivita = att_selected
            macro_area = "CORSI"

        dt_abb, str_abb = self._parse_date_or_str(self.entry_scad_abb.get())
        dt_cert, str_cert = self._parse_date_or_str(self.entry_scad_cert.get())
        dt_aics, str_aics = self._parse_date_or_str(self.entry_scad_aics.get())

        updated_data = {
            "nome": nome,
            "euro": self.entry_euro.get().strip(),
            "p": self.var_p.get(),
            "attivita": attivita,
            "macro_area": macro_area,
            "note": self.entry_note.get().strip(),
            "tshirt": self.entry_tshirt.get().strip(),
            "scad_abbonamento_dt": dt_abb,
            "scad_abbonamento_str": str_abb,
            "scad_cert_dt": dt_cert,
            "scad_cert_str": str_cert,
            "scad_aics_dt": dt_aics,
            "scad_aics_str": str_aics,
            "telefono": self.entry_tel.get().strip(),
        }

        if self.on_save:
            self.on_save(updated_data)

        self.destroy()
