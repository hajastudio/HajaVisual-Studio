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

# Importações dos seus modelos e serviços (mantém-se igual)
from .database import create_db_and_tables, get_session
from .models import (
    Entity, Phase, Asset, Agent, Project, Timeline, VideoClip, EntityCreate,
    EntityRead, EntityWithPhases, EntityWithAssets, PhaseCreate, PhaseRead,
    PhaseWithAssets, AssetCreate, AssetRead, AgentCreate, AgentRead,
    ProjectCreate, ProjectRead, TimelineCreate, TimelineRead, TimelineUpdate,
    TimelineWithClips, VideoClipCreate, VideoClipRead, VideoClipUpdate,
    VideoClipWithAsset, VideoClipBatchUpdate, VideoClipBatchResponse,
    ScriptGenerationRequest, ScriptGenerationResponse, SceneGenerationRequest,
    SceneGenerationResponse, CarouselGenerationRequest,
    CarouselGenerationResponse, CarouselSlide, BackgroundGenerationRequest,
    BackgroundGenerationResponse, VideoClipGenerationRequest,
    VideoClipGenerationResponse, SoundtrackSuggestionRequest,
    SoundtrackSuggestionResponse, TransitionSceneGenerationRequest,
    TransitionSceneGenerationResponse, EntityType, AssetType)
from .gemini_service import gemini_service

# --- CONFIGURAÇÃO DE CAMINHOS (MÉTODO À PROVA DE BALA) ---
# Calcula o caminho absoluto para a raiz do projeto, independentemente de onde o script é executado.
# Assume que este ficheiro (api.py) está em `backend/app/`.
# Assim, subimos três níveis para encontrar a raiz do projeto.
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
STATIC_DIR = PROJECT_ROOT / "frontend" / "dist"
UPLOADS_DIR = PROJECT_ROOT / "uploads"

# --- INICIALIZAÇÃO DA APLICAÇÃO ---
app = FastAPI(
    title="Creative Asset Management API",
    version="1.0.0",
    description="API for managing creative entities, phases, and assets")


# Evento de startup
@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    # Cria a pasta de uploads se não existir
    UPLOADS_DIR.mkdir(exist_ok=True)


# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ROTAS DA API ---
api_router = APIRouter()


# ... (COLE AQUI TODOS OS SEUS ENDPOINTS DA API, DE @api_router.get("/") ATÉ O FINAL)
# Exemplo de como deve começar:
@api_router.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to Creative Asset Management API!"}


# ... cole todos os outros endpoints aqui ...

# --- CONFIGURAÇÃO FINAL DO SERVIDOR ---

# 1. Monta todas as rotas da API sob o prefixo /api
app.include_router(api_router, prefix="/api")

# 2. Monta a pasta de uploads para que as imagens possam ser acedidas
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

# 3. Monta a pasta de assets (JS, CSS) da aplicação React
app.mount(
    "/assets",
    StaticFiles(directory=STATIC_DIR / "assets"),
    name="static-assets",
)


# 4. Rota "Apanha-Tudo" - A VERSÃO FINAL E CORRIGIDA
# Esta deve ser a ÚLTIMA rota. Se um pedido não for para /api, /uploads ou /assets,
# ele serve a aplicação React principal.
@app.get("/{full_path:path}",
         response_class=FileResponse,
         include_in_schema=False)
async def serve_react_app(full_path: str):
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        # Se não encontrar o ficheiro, retorna um erro claro
        return HTTPException(
            status_code=404,
            detail=f"Frontend build not found at {index_path}")
    return FileResponse(index_path)
