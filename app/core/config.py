from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ============================================================
    # CONEXION #2 - BASE DE DATOS PostgreSQL
    # Reemplaza con tu URL de Supabase o cualquier PostgreSQL en la nube
    # Formato: postgresql://USUARIO:CONTRASENA@HOST:PUERTO/NOMBRE_BD
    # La encuentras en: Supabase > Settings > Database > Connection String
    # ============================================================
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/gametracker"

    # ============================================================
    # SEGURIDAD JWT
    # Cambia SECRET_KEY por una clave aleatoria segura (min 32 caracteres)
    # Genera una con: python -c "import secrets; print(secrets.token_hex(32))"
    # ============================================================
    SECRET_KEY: str = "CAMBIA-ESTA-CLAVE-POR-UNA-SEGURA-DE-32-CARACTERES"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ============================================================
    # RAWG API KEY
    # Registrate gratis en https://rawg.io/apidocs
    # Ve a tu perfil > Get API Key y pega el token aqui
    # ============================================================
    RAWG_API_KEY: str = "TU-API-KEY-DE-RAWG-AQUI"
    RAWG_BASE_URL: str = "https://api.rawg.io/api"

    class Config:
        env_file = ".env"


settings = Settings()
