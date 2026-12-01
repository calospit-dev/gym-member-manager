import customtkinter as ctk
from PIL import Image
import os
from typing import Callable, Optional
from config import THEME, LOGO_ENJOY
from auth_manager import AuthManager

class LoginDialog(ctk.CTkToplevel):
    def __init__(self, parent, on_login_success: Callable[[str, str], None]):
        super().__init__(parent)
        self.auth_manager = AuthManager()
        self.on_login_success = on_login_success

        self.title("Accesso Operatore - Gym Manager")
        self.geometry("620x540")
        self.resizable(False, False)
        self.configure(fg_color=THEME["bg_main"])
        
        # Rendere modale e bloccare interazione con il genitore finché non si accede
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()

    def _on_close(self):
        # Se non ha effettuato il login e chiude la finestra, impostiamo di default Segreteria 01 o non chiudiamo
        # Se c'è già un operatore loggato nel genitore (cambio operatore), distruggiamo semplicemente
        if hasattr(self.master, "current_operator") and self.master.current_operator:
            self.destroy()
        else:
            # Login iniziale: entra come Segreteria 01 di default per non bloccare
            self.on_login_success("Segreteria 01", "secretary")
            self.destroy()

    def _build_ui(self):
        # Logo & Titolo
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(25, 10))

        if os.path.exists(LOGO_ENJOY):
            try:
                pil_img = Image.open(LOGO_ENJOY)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(75, 75))
                lbl_logo = ctk.CTkLabel(header, image=logo_img, text="")
                lbl_logo.pack()
            except Exception:
                pass

        lbl_gym = ctk.CTkLabel(
            header, 
            text="GYM MANAGER", 
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=THEME["gold"]
        )
        lbl_gym.pack(pady=(5, 0))

        lbl_sub = ctk.CTkLabel(
            header, 
            text="SELEZIONA L'OPERATORE DI TURNO", 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        lbl_sub.pack(pady=(2, 10))

        # Operators Scrollable Container
        operators_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", height=280)
        operators_frame.pack(fill="both", expand=True, padx=35, pady=10)

        operators = self.auth_manager.get_operators()

        for op in operators:
            self._create_operator_card(operators_frame, op)

    def _create_operator_card(self, parent, op: dict):
        name = op["name"]
        role = op.get("role", "secretary")
        requires_pwd = op.get("requires_password", False)

        card = ctk.CTkFrame(
            parent, 
            fg_color=THEME["card_bg"], 
            corner_radius=10, 
            border_width=1, 
            border_color=THEME["border"],
            height=60,
            cursor="hand2"
        )
        card.pack(fill="x", pady=6)
        card.pack_propagate(False)

        icon_str = "👑" if role == "admin" else "👩‍💼"
        accent_color = THEME["gold"] if role == "admin" else THEME["info"]

        # Icon
        lbl_icon = ctk.CTkLabel(
            card, 
            text=icon_str, 
            font=ctk.CTkFont(size=20),
            text_color=accent_color
        )
        lbl_icon.pack(side="left", padx=(15, 10))

        # Name & Subtitle
        text_box = ctk.CTkFrame(card, fg_color="transparent")
        text_box.pack(side="left", fill="y", pady=10)

        lbl_name = ctk.CTkLabel(
            text_box, 
            text=name, 
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=THEME["text_primary"]
        )
        lbl_name.pack(anchor="w")

        role_str = "Accesso con Password" if requires_pwd else "Accesso Diretto Immediato"
        lbl_role = ctk.CTkLabel(
            text_box, 
            text=role_str, 
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=THEME["text_muted"]
        )
        lbl_role.pack(anchor="w")

        # Action Button / Arrow
        btn_action = ctk.CTkButton(
            card, 
            text="Accedi ➜", 
            width=90, 
            height=32,
            fg_color=accent_color if not requires_pwd else THEME["card_subtle"],
            hover_color=THEME["gold_hover"] if not requires_pwd else THEME["border"],
            text_color="#121316" if not requires_pwd else THEME["text_primary"],
            command=lambda o=op: self._select_operator(o)
        )
        btn_action.pack(side="right", padx=15)

        # Bind whole card
        card.bind("<Button-1>", lambda e, o=op: self._select_operator(o))
        for w in [lbl_icon, text_box, lbl_name, lbl_role]:
            w.bind("<Button-1>", lambda e, o=op: self._select_operator(o))

    def _select_operator(self, op: dict):
        name = op["name"]
        role = op.get("role", "secretary")
        requires_pwd = op.get("requires_password", False)

        if not requires_pwd:
            self.on_login_success(name, role)
            self.destroy()
        else:
            self._prompt_password(op)

    def _prompt_password(self, op: dict):
        dialog = ctk.CTkInputDialog(
            text=f"Inserisci la password per '{op['name']}':\n(Password predefinita Admin: admin)", 
            title="Verifica Password Operatore"
        )
        entered_pwd = dialog.get_input()
        if entered_pwd is not None:
            ok, msg = self.auth_manager.verify_login(op["name"], entered_pwd)
            if ok:
                self.on_login_success(op["name"], op.get("role", "secretary"))
                self.destroy()
            else:
                # Mostra errore
                err_win = ctk.CTkToplevel(self)
                err_win.title("Errore di Accesso")
                err_win.geometry("320x150")
                err_win.configure(fg_color=THEME["bg_main"])
                err_win.transient(self)
                err_win.grab_set()

                ctk.CTkLabel(
                    err_win, 
                    text="❌ Password non corretta!", 
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    text_color=THEME["danger"]
                ).pack(pady=25)

                ctk.CTkButton(
                    err_win, 
                    text="OK", 
                    width=80, 
                    command=err_win.destroy
                ).pack()
