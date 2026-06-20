import os

# ── CROO SDK Configurations ──────────────────────────────────────────────────
CROO_API_URL = os.getenv("CROO_API_URL", "https://api.croo.network")
CROO_WS_URL  = os.getenv("CROO_WS_URL", "wss://api.croo.network/ws")
CROO_SDK_KEY = os.getenv("CROO_SDK_KEY", "")

# ── Local Server Configurations (for testing) ────────────────────────────────
MOCK_API_PORT = int(os.getenv("MOCK_API_PORT", "8080"))
MOCK_WS_PORT  = int(os.getenv("MOCK_WS_PORT", "8081"))

# Fallbacks for mock URLs if running in local test mode
if os.getenv("MOCK_MODE", "false").lower() == "true":
    CROO_API_URL = f"http://localhost:{MOCK_API_PORT}"
    CROO_WS_URL  = f"ws://localhost:{MOCK_WS_PORT}/ws"
