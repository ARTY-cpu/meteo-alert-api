"""
Point d'entrée de l'application FastAPI.
"""
import sys

from dotenv import load_dotenv

try:
    import python_multipart
except ImportError:
    python_multipart = None
else:
    # Avoid PendingDeprecationWarning from Starlette importing `multipart`.
    sys.modules.setdefault("multipart", python_multipart)

from fastapi import FastAPI

from app.controllers.alert_controller import router as outdoor_router
from app.controllers.weather_controller import router as weather_router

# Load .env early so OPENWEATHER_API_KEY is available at startup.
load_dotenv()

app = FastAPI(
    title="Météo & Recommandation de sortie",
    description=(
        "API REST en couches pour consulter la météo en temps réel "
        "et savoir si les conditions sont bonnes pour sortir."
    ),
    version="2.0.0",
)

app.include_router(weather_router)
app.include_router(outdoor_router)


@app.get("/", tags=["Santé"])
def root():
    return {"status": "ok", "message": "Météo & Recommandation de sortie — API opérationnelle"}


@app.get("/health", tags=["Santé"])
def health():
    return {"status": "healthy"}
