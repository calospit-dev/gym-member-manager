import os
import sys

# Rilevamento cartella base (sia se script Python che se eseguibile compilato PyInstaller)
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
    # Se ci troviamo in Release\SW_v1.0.0_Gemini, la radice è due livelli sopra
    ROOT_PROJECT_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    # Se ci troviamo in Sviluppo o Release, la radice del progetto è il genitore
    ROOT_PROJECT_DIR = os.path.dirname(BASE_DIR)

# File Excel: prioritariamente quello nella cartella principale del progetto
excel_in_root = os.path.join(ROOT_PROJECT_DIR, "REGISTRO SOCI.xlsx")
excel_in_base = os.path.join(BASE_DIR, "REGISTRO SOCI.xlsx")
if os.path.exists(excel_in_root):
    EXCEL_FILE = excel_in_root
elif os.path.exists(excel_in_base):
    EXCEL_FILE = excel_in_base
else:
    EXCEL_FILE = excel_in_root

BACKUP_DIR = os.path.join(BASE_DIR, "backup")
DATA_DIR = os.path.join(BASE_DIR, "gym_data")
OPERATORS_FILE = os.path.join(DATA_DIR, "operators.json")
AUDIT_LOG_FILE = os.path.join(DATA_DIR, "audit_log.json")

def get_asset_path(filename: str) -> str:
    # 1. Cerca nella cartella base dell'eseguibile
    p_base = os.path.join(BASE_DIR, filename)
    if os.path.exists(p_base):
        return p_base
    # 2. Cerca nella radice del progetto Gym Manager
    p_root = os.path.join(ROOT_PROJECT_DIR, filename)
    if os.path.exists(p_root):
        return p_root
    # 3. Cerca nella cartella grafica o assets se presente
    p_grafica = os.path.join(BASE_DIR, "grafica", filename)
    if os.path.exists(p_grafica):
        return p_grafica
    return p_base

# Loghi ufficiali
LOGO_ENJOY = get_asset_path("logo.jpeg")
LOGO_01 = get_asset_path("logo_01.jpeg")
LOGO_02 = get_asset_path("logo_02.jpeg")

# Informazioni Palestra
GYM_NAME = "GYM MANAGER"
GYM_LOCATION = "Example City"

# Palette Colori (Gym Manager Dark & Gold)
THEME = {
    "bg_main": "#121316",
    "bg_sidebar": "#16181D",
    "card_bg": "#1A1C22",
    "card_hover": "#22252E",
    "card_subtle": "#252833",
    "border": "#2E323D",
    "gold": "#D4AF37",
    "gold_hover": "#E5BE48",
    "gold_subtle": "#3D3213",
    "text_primary": "#FFFFFF",
    "text_secondary": "#9CA3AF",
    "text_muted": "#6B7280",
    "success": "#10B981",
    "success_bg": "#064E3B",
    "warning": "#F59E0B",
    "warning_bg": "#78350F",
    "danger": "#EF4444",
    "danger_bg": "#7F1D1D",
    "info": "#3B82F6",
    "info_bg": "#1E3A8A",
    "purple": "#A855F7",
    "purple_bg": "#581C87",
}

# Colonne Excel ufficiali
EXCEL_COLUMNS = [
    "COGNOME - NOME",
    "EURO",
    "P",
    "ATTIVITA'",
    "NOTE",
    "T-SHIRT",
    "SCAD. ABBONAMENTO",
    "SCAD. AICS",
    "SCAD. CERT. M",
    "NUMERI TELEFONO",
]
