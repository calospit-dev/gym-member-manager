import os
import json
import hashlib
from datetime import datetime
from config import OPERATORS_FILE, AUDIT_LOG_FILE

def hash_password(password: str) -> str:
    if not password:
        return ""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

class AuthManager:
    def __init__(self):
        self._ensure_files()

    def _ensure_files(self):
        os.makedirs(os.path.dirname(OPERATORS_FILE), exist_ok=True)
        if not os.path.exists(OPERATORS_FILE):
            default_operators = [
                {
                    "name": "Admin",
                    "role": "admin",
                    "requires_password": True,
                    "password_hash": hash_password("admin")
                },
                {
                    "name": "Segreteria 01",
                    "role": "secretary",
                    "requires_password": False,
                    "password_hash": ""
                },
                {
                    "name": "Segreteria 02",
                    "role": "secretary",
                    "requires_password": False,
                    "password_hash": ""
                },
                {
                    "name": "Segreteria 03",
                    "role": "secretary",
                    "requires_password": False,
                    "password_hash": ""
                }
            ]
            self._save_operators(default_operators)

        if not os.path.exists(AUDIT_LOG_FILE):
            self._save_audit_log([])

    def _load_operators(self):
        try:
            with open(OPERATORS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _save_operators(self, data):
        with open(OPERATORS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_operators(self):
        return self._load_operators()

    def get_operator(self, name: str):
        for op in self._load_operators():
            if op["name"].lower() == name.lower():
                return op
        return None

    def verify_login(self, name: str, password: str = ""):
        op = self.get_operator(name)
        if not op:
            return False, "Operatore non trovato"
        if not op.get("requires_password", False):
            return True, "Login effettuato"
        if op.get("password_hash") == hash_password(password):
            return True, "Login effettuato"
        return False, "Password non corretta"

    def add_operator(self, name: str, role: str = "secretary", password: str = "", requires_password: bool = False):
        name = name.strip()
        if not name:
            return False, "Il nome operatore non può essere vuoto"
        operators = self._load_operators()
        if any(op["name"].lower() == name.lower() for op in operators):
            return False, f"L'operatore '{name}' esiste già"

        new_op = {
            "name": name,
            "role": role,
            "requires_password": requires_password,
            "password_hash": hash_password(password) if requires_password else ""
        }
        operators.append(new_op)
        self._save_operators(operators)
        return True, f"Operatore '{name}' aggiunto con successo"

    def delete_operator(self, name: str):
        operators = self._load_operators()
        if name.lower() == "admin":
            return False, "Non è possibile eliminare l'operatore Admin principale"
        
        filtered = [op for op in operators if op["name"].lower() != name.lower()]
        if len(filtered) == len(operators):
            return False, "Operatore non trovato"
        
        self._save_operators(filtered)
        return True, f"Operatore '{name}' eliminato"

    def update_operator_password(self, name: str, new_password: str, requires_password: bool = True):
        operators = self._load_operators()
        found = False
        for op in operators:
            if op["name"].lower() == name.lower():
                op["requires_password"] = requires_password
                op["password_hash"] = hash_password(new_password) if requires_password else ""
                found = True
                break
        if found:
            self._save_operators(operators)
            return True, "Password aggiornata con successo"
        return False, "Operatore non trovato"

    # --- Audit Log ---
    def _load_audit_log(self):
        try:
            with open(AUDIT_LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _save_audit_log(self, data):
        with open(AUDIT_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def log_action(self, operator: str, action: str, details: str):
        logs = self._load_audit_log()
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": operator,
            "action": action,
            "details": details
        }
        logs.insert(0, entry) # Most recent first
        # Keep last 1000 actions
        if len(logs) > 1000:
            logs = logs[:1000]
        self._save_audit_log(logs)

    def get_audit_log(self, limit: int = 200):
        logs = self._load_audit_log()
        return logs[:limit]
