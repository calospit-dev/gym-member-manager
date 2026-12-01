import customtkinter as ctk
import os
from typing import Callable, Optional
from config import THEME, BACKUP_DIR
from auth_manager import AuthManager

class AdminDialog(ctk.CTkToplevel):
    def __init__(self, parent, on_operators_changed: Optional[Callable] = None):
        super().__init__(parent)
        self.auth_manager = AuthManager()
        self.on_operators_changed = on_operators_changed

        self.title("Pannello Amministratore - Gym Manager")
        self.geometry("880x640")
        self.configure(fg_color=THEME["bg_main"])
        
        self.transient(parent)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=THEME["card_bg"], height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        lbl_title = ctk.CTkLabel(
            header, 
            text="👑  PANNELLO AMMINISTRAZIONE GYM MANAGER", 
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_title.pack(side="left", padx=25, pady=15)

        # Tabview
        self.tabview = ctk.CTkTabview(self, fg_color=THEME["card_bg"])
        self.tabview.pack(fill="both", expand=True, padx=25, pady=15)

        self.tab_operators = self.tabview.add("👥 Gestione Operatori")
        self.tab_audit = self.tabview.add("📜 Registro Modifiche (Audit Log)")
        self.tab_backups = self.tabview.add("💾 Copie di Backup")

        self._build_operators_tab()
        self._build_audit_tab()
        self._build_backups_tab()

    # === TAB 1: OPERATORI ===
    def _build_operators_tab(self):
        # 2 colonne: lista a sinistra, form aggiunta a destra
        frame_list = ctk.CTkFrame(self.tab_operators, fg_color="transparent")
        frame_list.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        frame_add = ctk.CTkFrame(self.tab_operators, fg_color=THEME["card_subtle"], corner_radius=10, width=300)
        frame_add.pack(side="right", fill="y", padx=(10, 0), pady=10)
        frame_add.pack_propagate(False)

        # Lista Operatori
        lbl_list = ctk.CTkLabel(
            frame_list, 
            text="OPERATORI REGISTRATI NEL SISTEMA", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_list.pack(anchor="w", pady=(0, 8))

        self.scroll_ops = ctk.CTkScrollableFrame(frame_list, fg_color=THEME["bg_main"], corner_radius=8)
        self.scroll_ops.pack(fill="both", expand=True)

        self._refresh_operators_list()

        # Form Aggiungi Operatore
        lbl_add = ctk.CTkLabel(
            frame_add, 
            text="AGGIUNGI NUOVO OPERATORE", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_add.pack(anchor="w", padx=15, pady=(15, 10))

        lbl_op_name = ctk.CTkLabel(frame_add, text="Nome Operatore:", text_color=THEME["text_secondary"])
        lbl_op_name.pack(anchor="w", padx=15, pady=(4, 2))
        self.entry_op_name = ctk.CTkEntry(frame_add, placeholder_text="Es. Segreteria 04 o Mario")
        self.entry_op_name.pack(fill="x", padx=15, pady=(0, 10))

        lbl_op_role = ctk.CTkLabel(frame_add, text="Ruolo:", text_color=THEME["text_secondary"])
        lbl_op_role.pack(anchor="w", padx=15, pady=(4, 2))
        self.combo_op_role = ctk.CTkComboBox(frame_add, values=["Segreteria", "Admin"])
        self.combo_op_role.pack(fill="x", padx=15, pady=(0, 10))

        self.var_req_pwd = ctk.BooleanVar(value=False)
        self.chk_req_pwd = ctk.CTkCheckBox(
            frame_add, 
            text="Richiedi Password per l'accesso", 
            variable=self.var_req_pwd,
            command=self._toggle_pwd_field
        )
        self.chk_req_pwd.pack(anchor="w", padx=15, pady=(5, 10))

        self.entry_op_pwd = ctk.CTkEntry(frame_add, placeholder_text="Password operatore...", show="*")
        self.entry_op_pwd.pack(fill="x", padx=15, pady=(0, 15))
        self.entry_op_pwd.configure(state="disabled")

        btn_add = ctk.CTkButton(
            frame_add, 
            text="➕  Aggiungi Operatore", 
            fg_color=THEME["gold"],
            hover_color=THEME["gold_hover"],
            text_color="#121316",
            font=ctk.CTkFont(weight="bold"),
            command=self._create_operator
        )
        btn_add.pack(fill="x", padx=15, pady=10)

    def _toggle_pwd_field(self):
        if self.var_req_pwd.get():
            self.entry_op_pwd.configure(state="normal")
        else:
            self.entry_op_pwd.delete(0, "end")
            self.entry_op_pwd.configure(state="disabled")

    def _refresh_operators_list(self):
        for widget in self.scroll_ops.winfo_children():
            widget.destroy()

        operators = self.auth_manager.get_operators()
        for op in operators:
            row = ctk.CTkFrame(self.scroll_ops, fg_color=THEME["card_bg"], height=48, corner_radius=6)
            row.pack(fill="x", pady=4, padx=4)
            row.pack_propagate(False)

            icon = "👑" if op.get("role") == "admin" else "👩‍💼"
            lbl_name = ctk.CTkLabel(
                row, 
                text=f"{icon}  {op['name']}", 
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=THEME["text_primary"]
            )
            lbl_name.pack(side="left", padx=12)

            pwd_info = "🔒 Con Password" if op.get("requires_password") else "🔓 Accesso Libero"
            lbl_pwd = ctk.CTkLabel(
                row, 
                text=pwd_info, 
                font=ctk.CTkFont(size=11),
                text_color=THEME["text_muted"]
            )
            lbl_pwd.pack(side="left", padx=15)

            # Bottoni
            if op["name"].lower() != "admin":
                btn_del = ctk.CTkButton(
                    row, 
                    text="Elimina", 
                    width=65, 
                    height=28,
                    fg_color=THEME["danger"],
                    command=lambda n=op["name"]: self._delete_operator(n)
                )
                btn_del.pack(side="right", padx=8)

            btn_pwd = ctk.CTkButton(
                row, 
                text="Cambia Pwd", 
                width=85, 
                height=28,
                fg_color=THEME["card_subtle"],
                command=lambda n=op["name"]: self._change_operator_password(n)
            )
            btn_pwd.pack(side="right", padx=4)

    def _create_operator(self):
        name = self.entry_op_name.get().strip()
        if not name:
            return
        role_raw = self.combo_op_role.get().strip().lower()
        role = "admin" if "admin" in role_raw else "secretary"
        req_pwd = self.var_req_pwd.get()
        pwd = self.entry_op_pwd.get().strip() if req_pwd else ""

        ok, msg = self.auth_manager.add_operator(name, role, pwd, req_pwd)
        if ok:
            self.entry_op_name.delete(0, "end")
            self.entry_op_pwd.delete(0, "end")
            self._refresh_operators_list()
            if self.on_operators_changed:
                self.on_operators_changed()

    def _delete_operator(self, name: str):
        ok, msg = self.auth_manager.delete_operator(name)
        if ok:
            self._refresh_operators_list()
            if self.on_operators_changed:
                self.on_operators_changed()

    def _change_operator_password(self, name: str):
        dialog = ctk.CTkInputDialog(
            text=f"Inserisci la nuova password per '{name}':\n(Lascia vuoto per disattivare la password)",
            title="Cambio Password"
        )
        new_pwd = dialog.get_input()
        if new_pwd is not None:
            new_pwd = new_pwd.strip()
            req = bool(new_pwd)
            self.auth_manager.update_operator_password(name, new_pwd, req)
            self._refresh_operators_list()

    # === TAB 2: AUDIT LOG ===
    def _build_audit_tab(self):
        lbl_head = ctk.CTkLabel(
            self.tab_audit, 
            text="CRONOLOGIA MODIFICHE E OPERAZIONI SVOLTE SUL REGISTRO", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_head.pack(anchor="w", padx=10, pady=(10, 5))

        self.scroll_audit = ctk.CTkScrollableFrame(self.tab_audit, fg_color=THEME["bg_main"], corner_radius=8)
        self.scroll_audit.pack(fill="both", expand=True, padx=5, pady=5)

        logs = self.auth_manager.get_audit_log(200)
        if not logs:
            lbl_none = ctk.CTkLabel(
                self.scroll_audit, 
                text="Nessuna operazione ancora registrata nel log.",
                text_color=THEME["text_muted"]
            )
            lbl_none.pack(pady=20)
            return

        for entry in logs:
            row = ctk.CTkFrame(self.scroll_audit, fg_color=THEME["card_bg"], corner_radius=6)
            row.pack(fill="x", pady=3, padx=5)

            ctk.CTkLabel(
                row, 
                text=entry.get("timestamp", ""), 
                font=ctk.CTkFont(family="Consolas", size=11),
                text_color=THEME["text_secondary"],
                width=140
            ).pack(side="left", padx=8, pady=6)

            ctk.CTkLabel(
                row, 
                text=f"👤 {entry.get('operator', '')}", 
                font=ctk.CTkFont(weight="bold", size=11),
                text_color=THEME["gold"],
                width=110
            ).pack(side="left", padx=8)

            ctk.CTkLabel(
                row, 
                text=entry.get("action", ""), 
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=THEME["text_primary"],
                width=140
            ).pack(side="left", padx=8)

            ctk.CTkLabel(
                row, 
                text=entry.get("details", ""), 
                font=ctk.CTkFont(size=11),
                text_color=THEME["text_secondary"]
            ).pack(side="left", fill="x", expand=True, padx=8)

    # === TAB 3: BACKUPS ===
    def _build_backups_tab(self):
        lbl_head = ctk.CTkLabel(
            self.tab_backups, 
            text="COPIE DI SICUREZZA AUTOMATICHE DEL REGISTRO SOCI", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_head.pack(anchor="w", padx=10, pady=(10, 5))

        btn_bar = ctk.CTkFrame(self.tab_backups, fg_color="transparent")
        btn_bar.pack(fill="x", padx=10, pady=(0, 10))

        btn_open_folder = ctk.CTkButton(
            btn_bar, 
            text="📂  Apri Cartella Backup su Windows", 
            fg_color=THEME["card_subtle"],
            hover_color=THEME["card_hover"],
            command=lambda: os.startfile(BACKUP_DIR) if os.path.exists(BACKUP_DIR) else None
        )
        btn_open_folder.pack(side="left")

        self.scroll_backups = ctk.CTkScrollableFrame(self.tab_backups, fg_color=THEME["bg_main"], corner_radius=8)
        self.scroll_backups.pack(fill="both", expand=True, padx=5, pady=5)

        if not os.path.exists(BACKUP_DIR):
            return

        files = sorted([f for f in os.listdir(BACKUP_DIR) if f.endswith(".xlsx")], reverse=True)
        if not files:
            ctk.CTkLabel(
                self.scroll_backups, 
                text="I backup automatici verranno creati ad ogni modifica e salvataggio.",
                text_color=THEME["text_muted"]
            ).pack(pady=20)
            return

        for fname in files:
            fpath = os.path.join(BACKUP_DIR, fname)
            sz_kb = os.path.getsize(fpath) / 1024
            row = ctk.CTkFrame(self.scroll_backups, fg_color=THEME["card_bg"], height=40, corner_radius=6)
            row.pack(fill="x", pady=2, padx=5)
            row.pack_propagate(False)

            ctk.CTkLabel(
                row, 
                text=f"📄  {fname}", 
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=THEME["text_primary"]
            ).pack(side="left", padx=12)

            ctk.CTkLabel(
                row, 
                text=f"{sz_kb:.1f} KB", 
                font=ctk.CTkFont(size=11),
                text_color=THEME["text_muted"]
            ).pack(side="right", padx=15)
