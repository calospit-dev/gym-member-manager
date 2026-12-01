[Leggi in Italiano](README.it.md)

# Gym Member Manager

![Preview](docs/images/preview.jpg)

An open-source Python desktop and web-ready management system for gyms and fitness clubs, built with CustomTkinter and Excel integration.

## Features

- **Member Registry & Subscriptions (`member_service.py`, `member_dialog.py`):** Manage member profiles, active plans, expirations, and notes.
- **Excel Synchronization (`excel_manager.py`):** Import/export member records directly with `.xlsx` spreadsheets.
- **Role-Based Access (`auth_manager.py`, `login_dialog.py`, `admin_dialog.py`):** Admin and secretary operator profiles with optional password protection.
- **Web Launcher (`fitdesk/`):** Alternative local web interface.

## Requirements

- Python 3.10+
- `customtkinter`, `openpyxl`, `pillow`

## Quick Start

```bash
python main.py
```

## License

MIT

## Evolution & Changelog

- **Phase 1 — Excel Registry & Desktop UI:** Core member management and `.xlsx` synchronization built with CustomTkinter.
- **Phase 2 — Role Access & Web Launcher (`v1.0.0`):** Added admin/secretary role separation and local web interface (`fitdesk/`).
