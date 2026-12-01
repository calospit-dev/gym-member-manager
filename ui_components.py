import customtkinter as ctk
from typing import Callable, Optional
from config import THEME

class KpiCard(ctk.CTkFrame):
    def __init__(
        self, 
        master, 
        title: str, 
        value: str, 
        color: str, 
        icon: str = "", 
        command: Optional[Callable] = None,
        is_active: bool = False,
        **kwargs
    ):
        border_col = color if is_active else THEME["border"]
        super().__init__(
            master, 
            fg_color=THEME["card_bg"], 
            corner_radius=10, 
            border_width=2 if is_active else 1,
            border_color=border_col,
            cursor="hand2" if command else "arrow",
            **kwargs
        )
        self.command = command
        self.color = color

        accent_bar = ctk.CTkFrame(self, fg_color=color, height=4, corner_radius=2)
        accent_bar.pack(fill="x", padx=6, pady=(4, 0))

        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=12, pady=8)

        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x")

        lbl_icon = ctk.CTkLabel(header_frame, text=icon, font=ctk.CTkFont(size=14))
        lbl_icon.pack(side="left", padx=(0, 4))

        lbl_title = ctk.CTkLabel(
            header_frame, 
            text=title.upper(), 
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        lbl_title.pack(side="left")

        self.lbl_value = ctk.CTkLabel(
            content_frame, 
            text=value, 
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=color
        )
        self.lbl_value.pack(anchor="w", pady=(2, 0))

        if command:
            self.bind("<Button-1>", lambda e: command())
            for child in [accent_bar, content_frame, header_frame, lbl_icon, lbl_title, self.lbl_value]:
                child.bind("<Button-1>", lambda e: command())

    def update_value(self, value: str, is_active: bool = False):
        self.lbl_value.configure(text=value)
        self.configure(
            border_width=2 if is_active else 1,
            border_color=self.color if is_active else THEME["border"]
        )


class StatusBadge(ctk.CTkFrame):
    COLOR_MAP = {
        "success": (THEME["success_bg"], THEME["success"]),
        "valid": (THEME["success_bg"], THEME["success"]),
        "warning": (THEME["warning_bg"], THEME["warning"]),
        "expiring": (THEME["warning_bg"], THEME["warning"]),
        "danger": (THEME["danger_bg"], THEME["danger"]),
        "expired": (THEME["danger_bg"], THEME["danger"]),
        "info": (THEME["info_bg"], THEME["info"]),
        "purple": (THEME["purple_bg"], THEME["purple"]),
        "carnet": (THEME["purple_bg"], THEME["purple"]),
        "gray": ("#2B2E38", THEME["text_secondary"]),
        "gold": (THEME["gold_subtle"], THEME["gold"]),
    }

    def __init__(self, master, text: str = "", badge_type: str = "valid", **kwargs):
        bg_col, text_col = self.COLOR_MAP.get(badge_type, ("#2B2E38", THEME["text_secondary"]))

        super().__init__(
            master, 
            fg_color=bg_col, 
            corner_radius=6, 
            border_width=1, 
            border_color=text_col,
            **kwargs
        )

        self.label = ctk.CTkLabel(
            self, 
            text=text, 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=text_col
        )
        self.label.pack(padx=8, pady=2)

    def update_badge(self, text: str, badge_type: str = "valid"):
        bg_col, text_col = self.COLOR_MAP.get(badge_type, ("#2B2E38", THEME["text_secondary"]))
        self.configure(fg_color=bg_col, border_color=text_col)
        self.label.configure(text=text, text_color=text_col)
