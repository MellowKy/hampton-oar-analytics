import os

SECRET_KEY = os.getenv("SUPERSET_SECRET_KEY", "OAR_Secure_Local_Key_2026_ChangeMe")
TALISMAN_ENABLED = False

# Security overrides to allow file-system engines
PREVENT_UNSAFE_DB_CONNECTIONS = False

# Explicitly whitelist the duckdb engine string
ALLOWED_USER_DEFINED_DRIVERS = {
    "duckdb": "duckdb"
}