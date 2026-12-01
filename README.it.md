[Read in English](README.md)

# Gym Member Manager

![Preview](docs/images/preview.jpg)

Gestionale open-source in Python (desktop e web-ready) per palestre e centri fitness, realizzato con CustomTkinter e integrazione Excel.

## Funzionalità

- **Anagrafica Soci e Abbonamenti (`member_service.py`, `member_dialog.py`):** gestione profili soci, piani attivi, scadenze e note.
- **Sincronizzazione Excel (`excel_manager.py`):** importazione ed esportazione diretta con fogli `.xlsx`.
- **Accesso per Ruoli (`auth_manager.py`, `login_dialog.py`, `admin_dialog.py`):** profili Amministratore e Segreteria con protezione opzionale tramite password.
- **Launcher Web (`fitdesk/`):** interfaccia web locale alternativa.

## Requisiti

- Python 3.10+
- `customtkinter`, `openpyxl`, `pillow`

## Avvio rapido

```bash
python main.py
```

## Licenza

MIT
