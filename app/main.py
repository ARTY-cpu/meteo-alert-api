"""
Point d'entrée de l'application FastAPI.
"""
from fastapi import FastAPI
from app.controllers.weather_controller import router as weather_router
from app.controllers.alert_controller import router as outdoor_router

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
