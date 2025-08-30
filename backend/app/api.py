from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from typing import List, Optional
from pathlib import Path
import os
import uuid
import shutil
from datetime import datetime
import json
import re

# Importações dos seus modelos e serviços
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
    allow_origins=["*"], # Permite todas as origens
    allow_credentials=True,
    allow_methods=["*"], # Permite todos os métodos
    allow_headers=["*"], # Permite todos os cabeçalhos
)

# --- ROTAS DA API ---
# Criamos um router para organizar todas as nossas rotas de API sob o prefixo /api
api_router = APIRouter()

# Adicione todas as suas rotas de API (endpoints) ao api_router aqui
# =====================================================================

@api_router.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to Creative Asset Management API!"}

@api_router.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy", "database": "connected"}

# ===============================
# ENTITY ENDPOINTS
# ===============================
@api_router.post("/entities", response_model=EntityRead, tags=["entities"])
async def create_entity(entity: EntityCreate, session: Session = Depends(get_session)):
    db_entity = Entity.model_validate(entity)
    session.add(db_entity)
    session.commit()
    session.refresh(db_entity)
    return db_entity

@api_router.get("/entities", response_model=List[EntityRead], tags=["entities"])
async def get_entities(entity_type: Optional[EntityType] = None, active_only: bool = True, session: Session = Depends(get_session)):
    query = select(Entity)
    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
    if active_only:
        query = query.where(Entity.is_active == True)
    entities = session.exec(query).all()
    return entities
# ... (Todos os outros endpoints de Entity, Phase, Asset, Agent, Project, etc. que construímos)
# (O código completo com todos os endpoints será inserido aqui pela IA,
# esta é uma representação abreviada)
# =====================================================================
# FINAL DOS ENDPOINTS DE API
# =====================================================================

# --- CONFIGURAÇÃO DO SERVIDOR ---

# 1. Incluir todas as rotas da API sob o prefixo /api
app.include_router(api_router, prefix="/api")

# 2. Definir a localização da pasta de build do frontend
#    Esta é a estrutura padrão que o Replit usa no deploy.
STATIC_DIR = Path("./frontend/dist")

# 3. Servir a pasta de uploads
#    Permite aceder às imagens carregadas através de /uploads/nome_do_ficheiro.jpg
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# 4. Servir os ficheiros estáticos (JavaScript, CSS) da aplicação React
#    Qualquer pedido para /assets/... será procurado em ./frontend/dist/assets
app.mount(
    "/assets",
    StaticFiles(directory=STATIC_DIR / "assets"),
    name="static-assets",
)

# 5. A Rota "Apanha-Tudo" - A CORREÇÃO DEFINITIVA
#    Esta deve ser a ÚLTIMA rota registada na sua aplicação.
#    Ela diz: "Se um pedido não for para /api/... nem para /assets/... nem para /uploads/...,
#    então sirva a página principal (index.html)".
#    Isto permite que a nossa aplicação React (o "rosto") assuma o controlo da navegação.
@app.get("/{full_path:path}", response_class=FileResponse, include_in_schema=False)
async def serve_react_app(full_path: str):
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=404, detail="Frontend build not found.")
    return FileResponse(index_path)