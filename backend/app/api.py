from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from typing import List, Optional
import os
import uuid
import shutil
from pathlib import Path

# Importações dos seus modelos e serviços - MANTEMOS TUDO ISTO
from .database import create_db_and_tables, get_session
from .models import (
    Entity, Phase, Asset, Agent, Project, Timeline, VideoClip,
    EntityCreate, EntityRead, EntityWithPhases, EntityWithAssets,
    PhaseCreate, PhaseRead, PhaseWithAssets,
    AssetCreate, AssetRead,
    AgentCreate, AgentRead,
    ProjectCreate, ProjectRead,
    TimelineCreate, TimelineRead, TimelineUpdate, TimelineWithClips,
    VideoClipCreate, VideoClipRead, VideoClipUpdate, VideoClipWithAsset,
    VideoClipBatchUpdate, VideoClipBatchResponse,
    ScriptGenerationRequest, ScriptGenerationResponse,
    SceneGenerationRequest, SceneGenerationResponse,
    CarouselGenerationRequest, CarouselGenerationResponse, CarouselSlide,
    BackgroundGenerationRequest, BackgroundGenerationResponse,
    VideoClipGenerationRequest, VideoClipGenerationResponse,
    SoundtrackSuggestionRequest, SoundtrackSuggestionResponse,
    TransitionSceneGenerationRequest, TransitionSceneGenerationResponse,
    EntityType, AssetType
)
from .gemini_service import gemini_service

# --- INICIALIZAÇÃO DA APLICAÇÃO ---
app = FastAPI(
    title="Creative Asset Management API",
    version="1.0.0",
    description="API for managing creative entities, phases, and assets"
)

# Evento de startup para criar as tabelas da base de dados
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# --- ROTAS DA API ---
# Criamos um router para organizar todas as nossas rotas de API sob o prefixo /api
api_router = APIRouter()

# Adicione todas as suas rotas de API (endpoints) ao api_router aqui...
# (O código para /entities, /phases, /assets, /generate, etc. permanece exatamente o mesmo)

@api_router.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to Creative Asset Management API!"}

@api_router.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy", "database": "connected"}

# ===============================
# AQUI COMEÇAM TODOS OS SEUS ENDPOINTS DE API
# (Vou omiti-los para ser breve, mas eles devem estar aqui)
# ===============================
# ... (cole aqui TODOS os seus endpoints, desde ENTITY até IMAGE EDITING)
# Por exemplo:
@api_router.post("/entities", response_model=EntityRead, tags=["entities"])
async def create_entity(entity: EntityCreate, session: Session = Depends(get_session)):
    db_entity = Entity.model_validate(entity)
    session.add(db_entity)
    session.commit()
    session.refresh(db_entity)
    return db_entity

# ... (continue a colar todos os outros endpoints aqui)
# ===============================
# FINAL DOS SEUS ENDPOINTS DE API
# ===============================

# Incluímos todas as rotas da API no nosso 'app' principal, sob o prefixo /api
app.include_router(api_router, prefix="/api")

# --- SERVIR A APLICAÇÃO VISUAL (O "ROSTO" EM REACT) ---
# Esta é a parte corrigida e simplificada

# Define o caminho para a pasta onde a nossa aplicação visual (frontend) foi construída.
# Esta estrutura de pastas é a padrão para o Replit.
FRONTEND_DIST_DIR = Path("./frontend/dist")

# 1. Servir os ficheiros estáticos (JavaScript, CSS)
# Qualquer pedido que comece com /assets será procurado nesta pasta.
app.mount("/assets", StaticFiles(directory=FRONTEND_DIST_DIR / "assets"), name="static_assets")

# 2. Servir os ficheiros da raiz (favicon, etc.)
# Monta a raiz da pasta de distribuição para servir ficheiros como favicon.ico.
app.mount("/static", StaticFiles(directory=FRONTEND_DIST_DIR), name="static_root")

# 3. A Rota "Apanha-Tudo" (A Correção Final)
# Esta deve ser a ÚLTIMA rota da sua aplicação.
# Ela diz: "Se um pedido não corresponder a nenhuma rota da API (/api/...) nem a um ficheiro estático,
# então simplesmente sirva a página principal (index.html)".
# Isto permite que a nossa aplicação React (o "rosto") controle a navegação.
@app.get("/{full_path:path}", response_class=FileResponse, include_in_schema=False)
async def serve_react_app(full_path: str):
    index_path = FRONTEND_DIST_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found.")
    return FileResponse(index_path)
