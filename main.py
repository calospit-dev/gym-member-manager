import os
import sys
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
from datetime import datetime
from typing import List, Dict, Any, Optional

from config import THEME, LOGO_ENJOY, GYM_NAME, GYM_LOCATION, BASE_DIR
from excel_manager import ExcelManager
from auth_manager import AuthManager
from member_service import MemberService
from ui_components import KpiCard, StatusBadge
from member_dialog import MemberDialog
from login_dialog import LoginDialog
from admin_dialog import AdminDialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MemberRowView:
    """Widget Pool: Riga membro riutilizzabile per prestazioni ultra-veloci (0ms delay)."""
    def __init__(self, parent, on_renew_cb, on_edit_cb, on_del_cb):
        self.on_renew_cb = on_renew_cb
        self.on_edit_cb = on_edit_cb
        self.on_del_cb = on_del_cb
        self.current_member: Optional[Dict[str, Any]] = None

        self.card = ctk.CTkFrame(
            parent, 
            fg_color=THEME["card_bg"], 
            corner_radius=8, 
            border_width=1, 
            border_color=THEME["border"],
            height=46
        )
        self.card.pack_propagate(False)

        main_row = ctk.CTkFrame(self.card, fg_color="transparent")
        main_row.pack(fill="both", expand=True, padx=10, pady=5)

        # 1. Nome
        nome_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=240)
        nome_frame.pack(side="left")
        nome_frame.pack_propagate(False)
        self.lbl_nome = ctk.CTkLabel(
            nome_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["text_primary"],
            anchor="w"
        )
        self.lbl_nome.pack(fill="x")

        # 2. Quota
        self.lbl_euro = ctk.CTkLabel(
            main_row, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["gold"],
            width=80
        )
        self.lbl_euro.pack(side="left", padx=4)

        # 3. Attività / P
        self.att_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=130)
        self.att_frame.pack(side="left", padx=4)
        self.lbl_att = ctk.CTkLabel(
            self.att_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        self.lbl_att.pack(side="left")

        self.badge_p = StatusBadge(self.att_frame, text="P", badge_type="gold")

        # 4. Scadenza Abbonamento
        self.abb_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=180)
        self.abb_frame.pack(side="left", padx=4)
        self.badge_abb = StatusBadge(self.abb_frame, text="", badge_type="valid")
        self.badge_abb.pack()

        # 5. Certificato Medico
        self.cert_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=180)
        self.cert_frame.pack(side="left", padx=4)
        self.badge_cert = StatusBadge(self.cert_frame, text="", badge_type="valid")
        self.badge_cert.pack()

        # 6. AICS
        self.aics_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=160)
        self.aics_frame.pack(side="left", padx=4)
        self.badge_aics = StatusBadge(self.aics_frame, text="", badge_type="info")
        self.badge_aics.pack()

        # 7. T-Shirt
        self.tshirt_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=120)
        self.tshirt_frame.pack(side="left", padx=4)
        self.badge_ts = StatusBadge(self.tshirt_frame, text="", badge_type="purple")
        self.badge_ts.pack()

        # 8. Telefono
        self.lbl_tel = ctk.CTkLabel(
            main_row, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=THEME["text_secondary"],
            width=130
        )
        self.lbl_tel.pack(side="left", padx=4)

        # 9. Note
        self.note_frame = ctk.CTkFrame(main_row, fg_color="transparent", width=160)
        self.note_frame.pack(side="left", padx=4)
        self.note_frame.pack_propagate(False)
        self.lbl_note = ctk.CTkLabel(
            self.note_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=THEME["text_muted"],
            anchor="w"
        )
        self.lbl_note.pack(fill="x")

        # 10. Azioni
        actions_frame = ctk.CTkFrame(main_row, fg_color="transparent")
        actions_frame.pack(side="right")

        self.btn_renew = ctk.CTkButton(
            actions_frame, 
            text="⚡ Rinnova", 
            width=70, 
            height=28,
            fg_color=THEME["success"],
            hover_color=THEME["success_bg"],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._on_renew
        )
        self.btn_renew.pack(side="left", padx=3)

        self.btn_edit = ctk.CTkButton(
            actions_frame, 
            text="✏️", 
            width=32, 
            height=28,
            fg_color=THEME["card_subtle"],
            hover_color=THEME["card_hover"],
            command=self._on_edit
        )
        self.btn_edit.pack(side="left", padx=2)

        self.btn_del = ctk.CTkButton(
            actions_frame, 
            text="🗑️", 
            width=32, 
            height=28,
            fg_color=THEME["danger_bg"],
            hover_color=THEME["danger"],
            command=self._on_del
        )
        self.btn_del.pack(side="left", padx=2)

    def bind_member(self, member: Dict[str, Any]):
        self.current_member = member

        # Nome
        self.lbl_nome.configure(text=member.get("nome", ""))

        # Euro
        euro_val = member.get("euro", "")
        self.lbl_euro.configure(text=f"{euro_val} €" if euro_val else "-")

        # Attività
        att_text = member.get("attivita") or "SALA PESI"
        att_color = THEME["purple"] if member.get("attivita") else THEME["text_secondary"]
        self.lbl_att.configure(text=att_text, text_color=att_color)

        # Flag P
        if member.get("p"):
            self.badge_p.pack(side="left", padx=(4, 0))
        else:
            self.badge_p.pack_forget()

        # Scadenze con semafori
        _, label_abb, color_abb = MemberService.get_abbonamento_status(member)
        self.badge_abb.update_badge(label_abb, color_abb)

        _, label_cert, color_cert = MemberService.get_certificato_status(member)
        self.badge_cert.update_badge(f"🩺 {label_cert}", color_cert)

        _, label_aics, color_aics = MemberService.get_aics_status(member)
        self.badge_aics.update_badge(f"AICS: {label_aics}", color_aics)

        # T-Shirt
        tshirt_val = member.get("tshirt", "")
        if "SI" in tshirt_val.upper():
            self.badge_ts.update_badge(f"👕 {tshirt_val}", "purple")
        else:
            self.badge_ts.update_badge("👕 Da dare", "gray")

        # Telefono
        tel_val = member.get("telefono", "") or "-"
        self.lbl_tel.configure(text=f"📞 {tel_val}")

        # Note & Da Pagare
        note_val = member.get("note", "")
        is_da_pagare = MemberService.is_da_pagare(member)
        if is_da_pagare:
            self.lbl_note.configure(text=f"⚠️ {note_val}", text_color=THEME["danger"])
            self.card.configure(border_color=THEME["danger"])
        else:
            self.lbl_note.configure(text=note_val, text_color=THEME["text_muted"])
            self.card.configure(border_color=THEME["border"])

        self.card.pack(fill="x", pady=2, padx=2)

    def hide(self):
        self.card.pack_forget()

    def _on_renew(self):
        if self.current_member:
            self.on_renew_cb(self.current_member)

    def _on_edit(self):
        if self.current_member:
            self.on_edit_cb(self.current_member)

    def _on_del(self):
        if self.current_member:
            self.on_del_cb(self.current_member)


class GymManagerApp(ctk.CTk):
    PAGE_SIZE = 20

    def __init__(self):
        super().__init__()

        self.title("GYM MANAGER - Gestionale Registro Soci")
        self.geometry("1400x900")
        self.minsize(1100, 700)
        self.configure(fg_color=THEME["bg_main"])

        ico_path = os.path.join(BASE_DIR, "icona.ico")
        if os.path.exists(ico_path):
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass

        # Avvio a schermo intero nativo
        self.is_fullscreen = True
        self.attributes("-fullscreen", True)
        self.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.bind("<Escape>", lambda e: self.exit_fullscreen_prompt())

        # Manager & Servizi ad alta velocità
        self.excel_manager = ExcelManager()
        self.auth_manager = AuthManager()
        self.members: List[Dict[str, Any]] = []
        self.filtered_members: List[Dict[str, Any]] = []

        # Accesso automatico immediato richiesto (senza modale iniziale)
        self.current_operator = "Segreteria 01"
        self.current_role = "secretary"

        self.current_filter = "Tutti"
        self.search_query = ""
        self.current_page = 1
        self.row_pool: List[MemberRowView] = []
        self._search_timer = None

        # Costruzione Interfaccia
        self._build_header()
        self._build_kpi_bar()
        self._build_toolbar()
        self._build_member_list()
        self._build_pagination_bar()

        # Carica dati iniziali da cache ad altissima velocità
        self.load_data()

        # Orologio in tempo reale
        self._update_clock()

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)

    def exit_fullscreen_prompt(self):
        if self.is_fullscreen:
            self.toggle_fullscreen()

    # === TOP HEADER ===
    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color=THEME["card_bg"], height=75, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        left_box = ctk.CTkFrame(header, fg_color="transparent")
        left_box.pack(side="left", padx=20, pady=8)

        if os.path.exists(LOGO_ENJOY):
            try:
                pil_img = Image.open(LOGO_ENJOY)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(55, 55))
                lbl_logo = ctk.CTkLabel(left_box, image=logo_img, text="")
                lbl_logo.pack(side="left", padx=(0, 15))
            except Exception:
                pass

        titles_frame = ctk.CTkFrame(left_box, fg_color="transparent")
        titles_frame.pack(side="left")

        lbl_gym = ctk.CTkLabel(
            titles_frame, 
            text=GYM_NAME, 
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_gym.pack(anchor="w")

        lbl_sub = ctk.CTkLabel(
            titles_frame, 
            text=f"GESTIONALE REGISTRO SOCI  •  {GYM_LOCATION}", 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        lbl_sub.pack(anchor="w")

        self.lbl_clock = ctk.CTkLabel(
            header, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        self.lbl_clock.pack(side="left", padx=30)

        right_box = ctk.CTkFrame(header, fg_color="transparent")
        right_box.pack(side="right", padx=20)

        # Operatore Pill
        op_card = ctk.CTkFrame(right_box, fg_color=THEME["bg_main"], corner_radius=8, border_width=1, border_color=THEME["border"])
        op_card.pack(side="left", padx=8, pady=10)

        op_text_box = ctk.CTkFrame(op_card, fg_color="transparent")
        op_text_box.pack(side="left", padx=12, pady=6)

        self.lbl_operator = ctk.CTkLabel(
            op_text_box, 
            text=f"👤 {self.current_operator}", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["text_primary"]
        )
        self.lbl_operator.pack(anchor="w")

        self.lbl_operator_role = ctk.CTkLabel(
            op_text_box, 
            text="Segreteria (Accesso Diretto)", 
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=THEME["info"]
        )
        self.lbl_operator_role.pack(anchor="w")

        btn_switch_op = ctk.CTkButton(
            op_card, 
            text="Cambia", 
            width=65, 
            height=28,
            fg_color=THEME["card_subtle"],
            hover_color=THEME["card_hover"],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._switch_operator
        )
        btn_switch_op.pack(side="right", padx=(4, 8))

        btn_admin = ctk.CTkButton(
            right_box, 
            text="⚙️  Admin", 
            width=90, 
            height=36,
            fg_color=THEME["card_subtle"],
            hover_color=THEME["border"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self._open_admin_panel
        )
        btn_admin.pack(side="left", padx=6)

        btn_fs = ctk.CTkButton(
            right_box, 
            text="⛶  Schermo", 
            width=85, 
            height=36,
            fg_color=THEME["card_subtle"],
            hover_color=THEME["border"],
            font=ctk.CTkFont(size=12),
            command=self.toggle_fullscreen
        )
        btn_fs.pack(side="left", padx=4)

        btn_close = ctk.CTkButton(
            right_box, 
            text="✕", 
            width=40, 
            height=36,
            fg_color=THEME["danger_bg"],
            hover_color=THEME["danger"],
            command=self.destroy
        )
        btn_close.pack(side="left", padx=(4, 0))

    def _update_clock(self):
        now_str = datetime.now().strftime("%A %d/%m/%Y   %H:%M:%S")
        days_it = {
            "Monday": "Lunedì", "Tuesday": "Martedì", "Wednesday": "Mercoledì",
            "Thursday": "Giovedì", "Friday": "Venerdì", "Saturday": "Sabato", "Sunday": "Domenica"
        }
        for en, it in days_it.items():
            now_str = now_str.replace(en, it)
        self.lbl_clock.configure(text=now_str)
        self.after(1000, self._update_clock)

    def _switch_operator(self):
        LoginDialog(self, on_login_success=self._on_operator_logged_in)

    def _on_operator_logged_in(self, op_name: str, op_role: str):
        self.current_operator = op_name
        self.current_role = op_role
        self.lbl_operator.configure(text=f"👤 {self.current_operator}")
        if self.current_role == "admin":
            self.lbl_operator_role.configure(text="👑 Amministratore", text_color=THEME["gold"])
        else:
            self.lbl_operator_role.configure(text="Segreteria", text_color=THEME["info"])
        self.auth_manager.log_action(self.current_operator, "Accesso", "Cambio turno operatore")

    def _open_admin_panel(self):
        if self.current_role == "admin":
            AdminDialog(self, on_operators_changed=None)
        else:
            dialog = ctk.CTkInputDialog(
                text="Inserisci la password Amministratore:\n(Password predefinita: admin)",
                title="Accesso Area Riservata Admin"
            )
            pwd = dialog.get_input()
            if pwd:
                ok, _ = self.auth_manager.verify_login("Admin", pwd)
                if ok:
                    AdminDialog(self, on_operators_changed=None)
                else:
                    messagebox.showerror("Accesso Negato", "Password Amministratore errata!")

    # === KPI BAR / SEMAFORI ===
    def _build_kpi_bar(self):
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.pack(fill="x", padx=20, pady=(10, 4))

        for col in range(8):
            self.kpi_frame.grid_columnconfigure(col, weight=1)

        self.kpi_cards = {}
        cards_data = [
            ("TUTTI I SOCI", "0", THEME["gold"], "👥", "Tutti"),
            ("ABB. SCADUTI", "0", THEME["danger"], "🔴", "Scaduti"),
            ("ABB. IN SCADENZA", "0", THEME["warning"], "🟡", "In Scadenza (7 gg)"),
            ("CERT. DA RINNOVARE", "0", "#FB923C", "⚠️", "Certificati da Rinnovare"),
            ("AICS IN SCADENZA", "0", THEME["info"], "🔵", "AICS in Scadenza"),
            ("DA PAGARE", "0", THEME["danger"], "💰", "Da Pagare"),
            ("SALA PESI", "0", "#2DD4BF", "🏋️", "Sala Pesi"),
            ("CORSI (P)", "0", THEME["purple"], "🧘", "Corsi"),
        ]

        for idx, (title, val, color, icon, filt) in enumerate(cards_data):
            card = KpiCard(
                self.kpi_frame, 
                title=title, 
                value=val, 
                color=color, 
                icon=icon,
                command=lambda f=filt: self._set_filter(f)
            )
            card.grid(row=0, column=idx, padx=4, sticky="ew")
            self.kpi_cards[filt] = card

    def _refresh_kpi_cards(self):
        kpis = MemberService.compute_kpis(self.members)
        mapping = {
            "Tutti": str(kpis["totale"]),
            "Scaduti": str(kpis["abb_scaduti"]),
            "In Scadenza (7 gg)": str(kpis["abb_in_scadenza"]),
            "Certificati da Rinnovare": str(kpis["cert_scaduti_mancanti"]),
            "AICS in Scadenza": str(kpis["aics_in_scadenza"]),
            "Da Pagare": str(kpis["da_pagare"]),
            "Sala Pesi": str(kpis["sala_pesi"]),
            "Corsi": str(kpis["corsi"]),
        }
        for filt_key, card in self.kpi_cards.items():
            val = mapping.get(filt_key, "0")
            card.update_value(val, is_active=(self.current_filter == filt_key))

    # === TOOLBAR & RICERCA ===
    def _build_toolbar(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=20, pady=(4, 6))

        search_box = ctk.CTkFrame(toolbar, fg_color=THEME["card_bg"], corner_radius=8, height=42)
        search_box.pack(side="left", fill="x", expand=True, padx=(0, 15))
        search_box.pack_propagate(False)

        lbl_search_icon = ctk.CTkLabel(search_box, text="🔍", font=ctk.CTkFont(size=14))
        lbl_search_icon.pack(side="left", padx=(12, 6))

        self.entry_search = ctk.CTkEntry(
            search_box, 
            placeholder_text="Cerca socio per Cognome, Nome, Telefono, Attività o Note...",
            fg_color="transparent",
            border_width=0,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.entry_search.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", self._on_search_key_debounced)

        btn_new_member = ctk.CTkButton(
            toolbar, 
            text="➕  NUOVO SOCIO", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=THEME["gold"],
            hover_color=THEME["gold_hover"],
            text_color="#121316",
            height=42,
            width=170,
            command=self._open_new_member_dialog
        )
        btn_new_member.pack(side="right", padx=(8, 0))

        btn_sync = ctk.CTkButton(
            toolbar, 
            text="🔄  Ricarica Excel", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color=THEME["card_subtle"],
            hover_color=THEME["card_hover"],
            height=42,
            width=140,
            command=self.reload_from_excel
        )
        btn_sync.pack(side="right", padx=4)

        # Chips filtri
        chips_frame = ctk.CTkFrame(self, fg_color="transparent")
        chips_frame.pack(fill="x", padx=20, pady=(2, 6))

        self.filter_buttons = {}
        filters_list = [
            ("Tutti", "👥 Tutti"),
            ("Sala Pesi", "🏋️ Sala Pesi"),
            ("Corsi", "🧘 Corsi"),
            ("Scaduti", "🔴 Scaduti"),
            ("In Scadenza (7 gg)", "🟡 In Scadenza"),
            ("Certificati da Rinnovare", "⚠️ Certificati Medici"),
            ("AICS in Scadenza", "🔵 AICS"),
            ("Da Pagare", "💰 Da Pagare"),
            ("Flag P", "⭐ Flag P"),
        ]

        for filt_key, filt_label in filters_list:
            btn = ctk.CTkButton(
                chips_frame, 
                text=filt_label, 
                height=28,
                corner_radius=14,
                fg_color=THEME["gold_subtle"] if self.current_filter == filt_key else THEME["card_bg"],
                border_width=1,
                border_color=THEME["gold"] if self.current_filter == filt_key else THEME["border"],
                text_color=THEME["gold"] if self.current_filter == filt_key else THEME["text_secondary"],
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                command=lambda f=filt_key: self._set_filter(f)
            )
            btn.pack(side="left", padx=3)
            self.filter_buttons[filt_key] = btn

    def _set_filter(self, filter_name: str):
        self.current_filter = filter_name
        self.current_page = 1

        for k, btn in self.filter_buttons.items():
            if k == filter_name:
                btn.configure(fg_color=THEME["gold_subtle"], border_color=THEME["gold"], text_color=THEME["gold"])
            else:
                btn.configure(fg_color=THEME["card_bg"], border_color=THEME["border"], text_color=THEME["text_secondary"])

        self._refresh_kpi_cards()
        self._apply_filters_and_render()

    def _on_search_key_debounced(self, event):
        if self._search_timer:
            self.after_cancel(self._search_timer)
        self._search_timer = self.after(80, self._execute_search)

    def _execute_search(self):
        self.search_query = self.entry_search.get()
        self.current_page = 1
        self._apply_filters_and_render()

    # === LISTA SOCI & WIDGET POOL PER 0ms DELAY ===
    def _build_member_list(self):
        table_header = ctk.CTkFrame(self, fg_color=THEME["card_subtle"], height=32, corner_radius=6)
        table_header.pack(fill="x", padx=20, pady=(2, 2))
        table_header.pack_propagate(False)

        col_defs = [
            ("COGNOME E NOME", 240, "w", "left"),
            ("QUOTA", 80, "center", "left"),
            ("ATTIVITÀ / P", 130, "center", "left"),
            ("SCAD. ABBONAMENTO", 180, "center", "left"),
            ("CERTIFICATO MEDICO", 180, "center", "left"),
            ("TESSERA AICS", 160, "center", "left"),
            ("T-SHIRT", 120, "center", "left"),
            ("TELEFONO", 130, "center", "left"),
            ("NOTE", 160, "w", "left"),
            ("AZIONI RAPIDE", 160, "e", "right"),
        ]

        for title, width, anchor_pos, side_pos in col_defs:
            lbl = ctk.CTkLabel(
                table_header, 
                text=title, 
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                text_color=THEME["text_secondary"],
                anchor=anchor_pos,
                width=width
            )
            lbl.pack(side=side_pos, padx=6)

        self.scroll_list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_list.pack(fill="both", expand=True, padx=20, pady=(0, 2))

        # Creazione del Pool di 20 righe riutilizzabili (creati 1 sola volta in RAM)
        for _ in range(self.PAGE_SIZE):
            row_view = MemberRowView(
                self.scroll_list,
                on_renew_cb=self._quick_renew,
                on_edit_cb=self._open_edit_dialog,
                on_del_cb=self._delete_member
            )
            row_view.hide()
            self.row_pool.append(row_view)

    # === BARRA PAGINAZIONE ===
    def _build_pagination_bar(self):
        pag_bar = ctk.CTkFrame(self, fg_color=THEME["card_bg"], height=44, corner_radius=0)
        pag_bar.pack(fill="x", side="bottom")
        pag_bar.pack_propagate(False)

        self.lbl_page_info = ctk.CTkLabel(
            pag_bar, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        self.lbl_page_info.pack(side="left", padx=25)

        btn_box = ctk.CTkFrame(pag_bar, fg_color="transparent")
        btn_box.pack(side="right", padx=25)

        self.btn_prev_page = ctk.CTkButton(
            btn_box, 
            text="◀ Precedente", 
            width=110, 
            height=28,
            fg_color=THEME["card_subtle"],
            command=self._prev_page
        )
        self.btn_prev_page.pack(side="left", padx=4)

        self.btn_next_page = ctk.CTkButton(
            btn_box, 
            text="Successiva ▶", 
            width=110, 
            height=28,
            fg_color=THEME["card_subtle"],
            command=self._next_page
        )
        self.btn_next_page.pack(side="left", padx=4)

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._render_current_page()

    def _next_page(self):
        max_pages = max(1, (len(self.filtered_members) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        if self.current_page < max_pages:
            self.current_page += 1
            self._render_current_page()

    # === CARICAMENTO RAPIDO E RENDERING ===
    def load_data(self):
        # Carica in 10ms da cache JSON
        self.members = self.excel_manager.load_members(force_reload=False)
        self._refresh_kpi_cards()
        self._apply_filters_and_render()

    def reload_from_excel(self):
        # Ricaricamento esplicito dal file Excel originale
        self.members = self.excel_manager.load_members(force_reload=True)
        self._refresh_kpi_cards()
        self._apply_filters_and_render()
        messagebox.showinfo("Ricarica Completata", f"Dati sincronizzati da Excel!\nTotale soci caricati: {len(self.members)}")

    def _apply_filters_and_render(self):
        self.filtered_members = MemberService.filter_members(
            self.members, 
            filter_type=self.current_filter, 
            search_query=self.search_query
        )
        self._render_current_page()

    def _render_current_page(self):
        total_count = len(self.filtered_members)
        max_pages = max(1, (total_count + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        self.current_page = min(self.current_page, max_pages)

        start_idx = (self.current_page - 1) * self.PAGE_SIZE
        end_idx = min(start_idx + self.PAGE_SIZE, total_count)
        page_items = self.filtered_members[start_idx:end_idx]

        self.lbl_page_info.configure(
            text=f"Mostrati {start_idx + 1 if total_count > 0 else 0}-{end_idx} di {total_count} soci  |  Pagina {self.current_page} di {max_pages}"
        )

        self.btn_prev_page.configure(state="normal" if self.current_page > 1 else "disabled")
        self.btn_next_page.configure(state="normal" if self.current_page < max_pages else "disabled")

        # Riutilizzo del pool di righe pre-create (0ms, nessun widget distrutto o ricreato!)
        for i in range(self.PAGE_SIZE):
            row_view = self.row_pool[i]
            if i < len(page_items):
                row_view.bind_member(page_items[i])
            else:
                row_view.hide()

    # === OPERAZIONI SUI DATI ===
    def _quick_renew(self, member: Dict[str, Any]):
        nome = member.get("nome", "")
        confirm = messagebox.askyesno(
            "Rinnovo Rapido Abbonamento",
            f"Confermi il rinnovo di 1 mese per {nome}?\n(La scadenza verrà estesa di 30 giorni e sincronizzata subito su Excel)"
        )
        if not confirm:
            return

        MemberService.renew_abbonamento(member, months=1)
        self._sync_and_save(f"Rinnovo Rapido (+1 Mese): {nome}")

    def _open_new_member_dialog(self):
        def save_callback(new_data):
            self.members.insert(0, new_data)
            self._sync_and_save(f"Iscritto Nuovo Socio: {new_data.get('nome')}")

        MemberDialog(self, member=None, on_save=save_callback)

    def _open_edit_dialog(self, member: Dict[str, Any]):
        def save_callback(updated_data):
            member.update(updated_data)
            self._sync_and_save(f"Modificati Dati Socio: {member.get('nome')}")

        MemberDialog(self, member=member, on_save=save_callback)

    def _delete_member(self, member: Dict[str, Any]):
        nome = member.get("nome", "")
        confirm = messagebox.askyesno(
            "Conferma Eliminazione",
            f"Sei sicuro di voler eliminare definitivamente il socio '{nome}' dal registro?"
        )
        if not confirm:
            return

        self.members.remove(member)
        self._sync_and_save(f"Eliminato Socio: {nome}")

    def _sync_and_save(self, audit_detail: str):
        # 1. Salva subito in cache e sincronizza Excel
        ok, msg = self.excel_manager.save_all_members(self.members)
        if not ok:
            messagebox.showwarning("Attenzione Salvataggio Excel", msg)
        
        # 2. Audit Log
        self.auth_manager.log_action(self.current_operator, "Modifica Registro", audit_detail)

        # 3. Aggiorna UI istantaneamente
        self._refresh_kpi_cards()
        self._apply_filters_and_render()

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

    app = GymManagerApp()
    app.mainloop()

if __name__ == "__main__":
    main()
