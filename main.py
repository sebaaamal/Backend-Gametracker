from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.core.config import settings
from app.core.database import engine, Base

# Crear tablas al iniciar (en produccion usa Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GameTracker API",
    description="API REST para la app GameTracker",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI: abre http://localhost:8000/docs para probar la API
    redoc_url="/redoc"
)

# ============================================================
# CONEXION #1 - CORS
# Agrega aqui la URL de tu app Android en produccion
# Para desarrollo local usa "*"
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # <-- CAMBIAR en produccion por la URL real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "GameTracker API funcionando", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
