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

## Evoluzione e Changelog

- **Fase 1 — Registro Excel e GUI Desktop:** Gestione anagrafica soci e sincronizzazione `.xlsx` con CustomTkinter.
- **Fase 2 — Accesso per Ruoli e Launcher Web (`v1.0.0`):** Aggiunta separazione ruoli Admin/Segreteria e interfaccia web locale (`fitdesk/`).
