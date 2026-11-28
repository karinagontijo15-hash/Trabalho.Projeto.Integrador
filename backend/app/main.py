import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
import app.models  # Garante que todos os modelos sejam registrados
from app.core.seed import seed_database

from app.api.auth import router as auth_router
from app.api.categories import router as categories_router
from app.api.transactions import router as transactions_router
from app.api.goals import router as goals_router
from app.api.savings_boxes import router as savings_boxes_router

# Cria as tabelas do banco automaticamente (compatível com SQLite e PostgreSQL)
Base.metadata.create_all(bind=engine)

# Popula automaticamente o banco com dados fictícios das personas (Ana e Carlos)
try:
    with SessionLocal() as db_session:
        seed_database(db_session)
except Exception as e:
    print(f"[Aviso] Seed inicial: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API RESTful do sistema de gestão financeira pessoal FinanEasy - UNICEPLAC."
)

# Configuração de CORS com suporte estrito a Cookies HttpOnly (credentials=True)
origins = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro dos roteadores de API
app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["Autenticação"])
app.include_router(categories_router, prefix=f"{settings.API_V1_STR}/categories", tags=["Categorias"])
app.include_router(transactions_router, prefix=f"{settings.API_V1_STR}/transactions", tags=["Movimentações (Receitas e Despesas)"])
app.include_router(goals_router, prefix=f"{settings.API_V1_STR}/goals", tags=["Metas Financeiras"])
app.include_router(savings_boxes_router, prefix=f"{settings.API_V1_STR}/savings-boxes", tags=["Caixinhas de Economia"])

@app.get("/api/health", tags=["Status"])
def health_check():
    return {"status": "ok", "app": settings.PROJECT_NAME, "version": settings.VERSION}

# Se existir a pasta frontend no mesmo projeto, monta os arquivos estáticos
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/", tags=["Interface Web"])
    def serve_frontend_index():
        return FileResponse(os.path.join(frontend_path, "index.html"))

    @app.get("/login", tags=["Interface Web"])
    def serve_frontend_login():
        return FileResponse(os.path.join(frontend_path, "login.html"))

    @app.get("/dashboard", tags=["Interface Web"])
    def serve_frontend_dashboard():
        return FileResponse(os.path.join(frontend_path, "dashboard.html"))
