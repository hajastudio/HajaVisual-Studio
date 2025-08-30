from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from typing import List, Optional
import os
import uuid
import shutil
from pathlib import Path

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

app = FastAPI(
    title="Creative Asset Management API",
    version="1.0.0",
    description="API for managing creative entities, phases, and assets")

# Global variable to store the frontend path
_frontend_dist_path = None




# CORS configuration for Replit - Allow all origins for development
app.add_middleware(CORSMiddleware,
                   allow_origins=["*"],
                   allow_credentials=True,
                   allow_methods=["*"],
                   allow_headers=["*"])

# IMMEDIATE STATIC FILE MOUNTING - Don't wait for startup
print("🚀 MOUNTING STATIC FILES IMMEDIATELY...")
uploads_dir = Path("uploads")
uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Mount assets directly at module level
asset_paths = [
    Path("../dist/assets"),  # Deployment
    Path("../frontend/dist/assets"),  # Development from backend/
    Path("frontend/dist/assets"),  # Development from root
]

_frontend_dist_path = None
for assets_path in asset_paths:
    print(f"🔍 Trying to mount: {assets_path.resolve()}")
    if assets_path.exists():
        js_files = list(assets_path.glob("*.js"))
        print(f"📁 Found {len(js_files)} JS files")
        if js_files:
            try:
                app.mount("/assets",
                          StaticFiles(directory=str(assets_path)),
                          name="assets")
                print(f"✅ ASSETS MOUNTED: {assets_path.resolve()}")
                _frontend_dist_path = assets_path.parent
                break
            except Exception as e:
                print(f"❌ Mount failed: {e}")
        else:
            print(f"📁 No JS files found")
    else:
        print(f"❌ Path doesn't exist")

if _frontend_dist_path is None:
    print("💥 FAILED TO MOUNT ASSETS - BLANK SCREEN INEVITABLE!")
    # Create emergency mount
    emergency_assets = Path("../dist/assets")
    emergency_assets.mkdir(parents=True, exist_ok=True)
    app.mount("/assets",
              StaticFiles(directory=str(emergency_assets)),
              name="assets")
    _frontend_dist_path = emergency_assets.parent
    print(f"🆘 Emergency mount: {emergency_assets}")


# Simplified startup function
@app.on_event("startup")
def setup_remaining():
    print(
        "✅ Startup completed - static files should be mounted at module level")


# Serve React app for root and SPA routes
@app.get("/", include_in_schema=False)
async def serve_spa():
    """Serve the React SPA index.html"""
    global _frontend_dist_path

    if _frontend_dist_path is None:
        # Find the frontend dist directory
        current_file = Path(__file__).resolve()
        possible_paths = [
            current_file.parent.parent.parent / "frontend" /
            "dist",  # From backend/app/api.py
            Path("frontend/dist").resolve(),  # From project root
            Path("../frontend/dist").resolve(),  # Relative from backend/
            Path("./dist").resolve(),  # If dist is in same directory
        ]

        for path in possible_paths:
            if path.exists() and (path / "index.html").exists():
                _frontend_dist_path = path
                break

    if _frontend_dist_path and (_frontend_dist_path / "index.html").exists():
        return FileResponse(str(_frontend_dist_path / "index.html"))
    else:
        raise HTTPException(status_code=404,
                            detail="Frontend build files not found")


# Create API router for all API endpoints
api_router = APIRouter()


@api_router.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to Creative Asset Management API!"}


@api_router.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy", "database": "connected"}


# Serve individual static files from dist root (like vite.svg, manifest.json, etc.)
@app.get("/vite.svg", include_in_schema=False)
@app.get("/manifest.json", include_in_schema=False)
@app.get("/favicon.ico", include_in_schema=False)
async def serve_root_static(request: Request):
    """Serve static files from the frontend dist root"""
    global _frontend_dist_path

    if _frontend_dist_path is None:
        # Find the frontend dist directory (same logic as before)
        current_file = Path(__file__).resolve()
        possible_paths = [
            current_file.parent.parent.parent / "frontend" / "dist",
            Path("frontend/dist").resolve(),
            Path("../frontend/dist").resolve(),
            Path("./dist").resolve(),
        ]

        for path_option in possible_paths:
            if path_option.exists() and (path_option / "index.html").exists():
                _frontend_dist_path = path_option
                break

    if _frontend_dist_path:
        # Extract the requested filename from the URL
        filename = request.url.path.lstrip('/')
        file_path = _frontend_dist_path / filename

        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))

    raise HTTPException(status_code=404, detail="Static file not found")


# ===============================
# ENTITY ENDPOINTS
# ===============================


@api_router.post("/entities", response_model=EntityRead, tags=["entities"])
async def create_entity(entity: EntityCreate,
                        session: Session = Depends(get_session)):
    """Create a new entity (character, style, etc.)"""
    db_entity = Entity.model_validate(entity)
    session.add(db_entity)
    session.commit()
    session.refresh(db_entity)
    return db_entity


@api_router.get("/entities",
                response_model=List[EntityRead],
                tags=["entities"])
async def get_entities(entity_type: EntityType = None,
                       active_only: bool = True,
                       session: Session = Depends(get_session)):
    """Get all entities with optional filtering"""
    query = select(Entity)

    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
    if active_only:
        query = query.where(Entity.is_active == True)

    entities = session.exec(query).all()
    return entities


@api_router.get("/entities/{entity_id}",
                response_model=EntityRead,
                tags=["entities"])
async def get_entity(entity_id: int, session: Session = Depends(get_session)):
    """Get a specific entity by ID"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@api_router.get("/entities/{entity_id}/with-phases",
                response_model=EntityWithPhases,
                tags=["entities"])
async def get_entity_with_phases(entity_id: int,
                                 session: Session = Depends(get_session)):
    """Get entity with all its phases"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@api_router.get("/entities/{entity_id}/with-assets",
                response_model=EntityWithAssets,
                tags=["entities"])
async def get_entity_with_assets(entity_id: int,
                                 session: Session = Depends(get_session)):
    """Get entity with all its assets"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@api_router.put("/entities/{entity_id}",
                response_model=EntityRead,
                tags=["entities"])
async def update_entity(entity_id: int,
                        entity_update: EntityCreate,
                        session: Session = Depends(get_session)):
    """Update an entity"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    entity_data = entity_update.model_dump(exclude_unset=True)
    for key, value in entity_data.items():
        setattr(entity, key, value)

    session.add(entity)
    session.commit()
    session.refresh(entity)
    return entity


@api_router.delete("/entities/{entity_id}", tags=["entities"])
async def delete_entity(entity_id: int,
                        session: Session = Depends(get_session)):
    """Soft delete an entity"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    entity.is_active = False
    session.add(entity)
    session.commit()
    return {"message": "Entity deleted successfully"}


# ===============================
# PHASE ENDPOINTS
# ===============================


@api_router.post("/phases", response_model=PhaseRead, tags=["phases"])
async def create_phase(phase: PhaseCreate,
                       session: Session = Depends(get_session)):
    """Create a new phase for an entity"""
    # Verify entity exists
    entity = session.get(Entity, phase.entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    db_phase = Phase.model_validate(phase)
    session.add(db_phase)
    session.commit()
    session.refresh(db_phase)
    return db_phase


@api_router.get("/phases", response_model=List[PhaseRead], tags=["phases"])
async def get_phases(entity_id: int = None,
                     active_only: bool = True,
                     session: Session = Depends(get_session)):
    """Get phases with optional filtering by entity"""
    query = select(Phase)

    if entity_id:
        query = query.where(Phase.entity_id == entity_id)
    if active_only:
        query = query.where(Phase.is_active == True)

    query = query.order_by(Phase.order_index)
    phases = session.exec(query).all()
    return phases


@api_router.get("/phases/{phase_id}",
                response_model=PhaseRead,
                tags=["phases"])
async def get_phase(phase_id: int, session: Session = Depends(get_session)):
    """Get a specific phase by ID"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return phase


@api_router.get("/phases/{phase_id}/with-assets",
                response_model=PhaseWithAssets,
                tags=["phases"])
async def get_phase_with_assets(phase_id: int,
                                session: Session = Depends(get_session)):
    """Get phase with all its assets"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return phase


@api_router.put("/phases/{phase_id}",
                response_model=PhaseRead,
                tags=["phases"])
async def update_phase(phase_id: int,
                       phase_update: PhaseCreate,
                       session: Session = Depends(get_session)):
    """Update a phase"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    phase_data = phase_update.model_dump(exclude_unset=True)
    for key, value in phase_data.items():
        setattr(phase, key, value)

    session.add(phase)
    session.commit()
    session.refresh(phase)
    return phase


@api_router.delete("/phases/{phase_id}", tags=["phases"])
async def delete_phase(phase_id: int, session: Session = Depends(get_session)):
    """Soft delete a phase"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    phase.is_active = False
    session.add(phase)
    session.commit()
    return {"message": "Phase deleted successfully"}


# ===============================
# ASSET ENDPOINTS
# ===============================


@api_router.post("/assets", response_model=AssetRead, tags=["assets"])
async def create_asset(asset: AssetCreate,
                       session: Session = Depends(get_session)):
    """Create a new asset (prompt, reference, etc.)"""
    # Verify entity exists
    entity = session.get(Entity, asset.entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    # Verify phase exists if provided
    if asset.phase_id:
        phase = session.get(Phase, asset.phase_id)
        if not phase:
            raise HTTPException(status_code=404, detail="Phase not found")
        if phase.entity_id != asset.entity_id:
            raise HTTPException(
                status_code=400,
                detail="Phase does not belong to the specified entity")

    db_asset = Asset.model_validate(asset)
    session.add(db_asset)
    session.commit()
    session.refresh(db_asset)
    return db_asset


@api_router.get("/assets", response_model=List[AssetRead], tags=["assets"])
async def get_assets(entity_id: int = None,
                     phase_id: int = None,
                     asset_type: AssetType = None,
                     active_only: bool = True,
                     session: Session = Depends(get_session)):
    """Get assets with optional filtering"""
    query = select(Asset)

    if entity_id:
        query = query.where(Asset.entity_id == entity_id)
    if phase_id:
        query = query.where(Asset.phase_id == phase_id)
    if asset_type:
        query = query.where(Asset.asset_type == asset_type)
    if active_only:
        query = query.where(Asset.is_active == True)

    assets = session.exec(query).all()
    return assets


@api_router.get("/assets/{asset_id}",
                response_model=AssetRead,
                tags=["assets"])
async def get_asset(asset_id: int, session: Session = Depends(get_session)):
    """Get a specific asset by ID"""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset


@api_router.put("/assets/{asset_id}",
                response_model=AssetRead,
                tags=["assets"])
async def update_asset(asset_id: int,
                       asset_update: AssetCreate,
                       session: Session = Depends(get_session)):
    """Update an asset"""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    asset_data = asset_update.model_dump(exclude_unset=True)
    for key, value in asset_data.items():
        setattr(asset, key, value)

    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


@api_router.delete("/assets/{asset_id}", tags=["assets"])
async def delete_asset(asset_id: int, session: Session = Depends(get_session)):
    """Soft delete an asset"""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    asset.is_active = False
    session.add(asset)
    session.commit()
    return {"message": "Asset deleted successfully"}


@api_router.post("/assets/upload", response_model=AssetRead, tags=["assets"])
async def upload_asset(file: UploadFile = File(...),
                       entity_id: int = Form(...),
                       phase_id: int = Form(None),
                       name: str = Form(...),
                       session: Session = Depends(get_session)):
    """Upload an image file and create an asset record"""

    # Validate file type
    allowed_extensions = {".png", ".jpg", ".jpeg", ".svg"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=
            f"File type not allowed. Supported types: {', '.join(allowed_extensions)}"
        )

    # Verify entity exists
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    # Verify phase exists if provided
    if phase_id:
        phase = session.get(Phase, phase_id)
        if not phase:
            raise HTTPException(status_code=404, detail="Phase not found")
        if phase.entity_id != entity_id:
            raise HTTPException(
                status_code=400,
                detail="Phase does not belong to the specified entity")

    # Create uploads directory if it doesn't exist
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = upload_dir / unique_filename

    try:
        # Save file to disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Create asset record in database
        asset_data = AssetCreate(
            name=name,
            asset_type=AssetType.IMAGE,
            content=f"Uploaded image: {file.filename}",
            file_path=str(file_path),
            entity_id=entity_id,
            phase_id=phase_id,
            asset_metadata=
            f'{{"original_filename": "{file.filename}", "file_size": {file.size}, "content_type": "{file.content_type}"}}'
        )

        db_asset = Asset.model_validate(asset_data)
        session.add(db_asset)
        session.commit()
        session.refresh(db_asset)

        return db_asset

    except Exception as e:
        # Clean up file if database operation fails
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500,
                            detail=f"Failed to upload file: {str(e)}")


# ===============================
# AGENT ENDPOINTS
# ===============================


@api_router.post("/agents", response_model=AgentRead, tags=["agents"])
async def create_agent(agent: AgentCreate,
                       session: Session = Depends(get_session)):
    """Create a new AI agent with system prompt"""
    db_agent = Agent.model_validate(agent)
    session.add(db_agent)
    session.commit()
    session.refresh(db_agent)
    return db_agent


@api_router.get("/agents", response_model=List[AgentRead], tags=["agents"])
async def get_agents(active_only: bool = True,
                     session: Session = Depends(get_session)):
    """Get all agents"""
    query = select(Agent)

    if active_only:
        query = query.where(Agent.is_active == True)

    agents = session.exec(query).all()
    return agents


@api_router.get("/agents/{agent_id}",
                response_model=AgentRead,
                tags=["agents"])
async def get_agent(agent_id: int, session: Session = Depends(get_session)):
    """Get a specific agent by ID"""
    agent = session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@api_router.put("/agents/{agent_id}",
                response_model=AgentRead,
                tags=["agents"])
async def update_agent(agent_id: int,
                       agent_update: AgentCreate,
                       session: Session = Depends(get_session)):
    """Update an agent"""
    agent = session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent_data = agent_update.model_dump(exclude_unset=True)
    for key, value in agent_data.items():
        setattr(agent, key, value)

    session.add(agent)
    session.commit()
    session.refresh(agent)
    return agent


@api_router.delete("/agents/{agent_id}", tags=["agents"])
async def delete_agent(agent_id: int, session: Session = Depends(get_session)):
    """Soft delete an agent"""
    agent = session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent.is_active = False
    session.add(agent)
    session.commit()
    return {"message": "Agent deleted successfully"}


# ===============================
# PROJECT ENDPOINTS
# ===============================


@api_router.post("/projects", response_model=ProjectRead, tags=["projects"])
async def create_project(project: ProjectCreate,
                         session: Session = Depends(get_session)):
    """Create a new project"""
    db_project = Project.model_validate(project)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project


@api_router.get("/projects",
                response_model=List[ProjectRead],
                tags=["projects"])
async def get_projects(active_only: bool = True,
                       session: Session = Depends(get_session)):
    """Get all projects"""
    query = select(Project)

    if active_only:
        query = query.where(Project.is_active == True)

    projects = session.exec(query).all()
    return projects


@api_router.get("/projects/{project_id}",
                response_model=ProjectRead,
                tags=["projects"])
async def get_project(project_id: int,
                      session: Session = Depends(get_session)):
    """Get a specific project by ID"""
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@api_router.put("/projects/{project_id}",
                response_model=ProjectRead,
                tags=["projects"])
async def update_project(project_id: int,
                         project_update: ProjectCreate,
                         session: Session = Depends(get_session)):
    """Update a project"""
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project_data = project_update.model_dump(exclude_unset=True)
    for key, value in project_data.items():
        setattr(project, key, value)

    session.add(project)
    session.commit()
    session.refresh(project)
    return project


@api_router.delete("/projects/{project_id}", tags=["projects"])
async def delete_project(project_id: int,
                         session: Session = Depends(get_session)):
    """Soft delete a project"""
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project.is_active = False
    session.add(project)
    session.commit()
    return {"message": "Project deleted successfully"}


# ===============================
# SCRIPT GENERATION ENDPOINT
# ===============================


@api_router.post("/generate/roteiro",
                 response_model=ScriptGenerationResponse,
                 tags=["generation"])
async def generate_roteiro(request: ScriptGenerationRequest,
                           session: Session = Depends(get_session)):
    """Generate a script (roteiro) using an AI agent and user's idea"""

    # Fetch the agent from database
    agent = session.get(Agent, request.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    if not agent.is_active:
        raise HTTPException(status_code=400, detail="Agent is not active")

    try:
        # Generate script using Gemini service
        script = gemini_service.generate_script_sync(
            user_idea=request.idea,
            system_prompt=agent.system_prompt,
            model_name=agent.model_name,
            temperature=agent.temperature,
            max_tokens=agent.max_tokens)

        from datetime import datetime

        response = ScriptGenerationResponse(script=script,
                                            agent_name=agent.name,
                                            timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Failed to generate script: {str(e)}")


@api_router.post("/generate/scene",
                 response_model=SceneGenerationResponse,
                 tags=["generation"])
async def generate_scene(request: SceneGenerationRequest,
                         session: Session = Depends(get_session)):
    """Generate a scene description by combining assets from entity, phase, scenario, and style"""

    # Fetch all required entities from database
    entity = session.get(Entity, request.entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    phase = session.get(Phase, request.phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    scenario_entity = session.get(Entity, request.scenario_entity_id)
    if not scenario_entity:
        raise HTTPException(status_code=404,
                            detail="Scenario entity not found")

    style_entity = session.get(Entity, request.style_entity_id)
    if not style_entity:
        raise HTTPException(status_code=404, detail="Style entity not found")

    # Collect all assets for each component
    asset_query = select(Asset).where(Asset.is_active == True)

    # Get assets for the main entity
    entity_assets = session.exec(
        asset_query.where(Asset.entity_id == request.entity_id)).all()

    # Get assets for the specific phase
    phase_assets = session.exec(
        asset_query.where(Asset.phase_id == request.phase_id)).all()

    # Get assets for the scenario entity
    scenario_assets = session.exec(
        asset_query.where(
            Asset.entity_id == request.scenario_entity_id)).all()

    # Get assets for the style entity
    style_assets = session.exec(
        asset_query.where(Asset.entity_id == request.style_entity_id)).all()

    # Combine all prompts into sections
    prompt_sections = []

    if entity_assets:
        entity_prompts = [asset.content for asset in entity_assets]
        prompt_sections.append(
            f"CHARACTER ({entity.name}): {' | '.join(entity_prompts)}")

    if phase_assets:
        phase_prompts = [asset.content for asset in phase_assets]
        prompt_sections.append(
            f"PHASE ({phase.name}): {' | '.join(phase_prompts)}")

    if scenario_assets:
        scenario_prompts = [asset.content for asset in scenario_assets]
        prompt_sections.append(
            f"SCENARIO ({scenario_entity.name}): {' | '.join(scenario_prompts)}"
        )

    if style_assets:
        style_prompts = [asset.content for asset in style_assets]
        prompt_sections.append(
            f"STYLE ({style_entity.name}): {' | '.join(style_prompts)}")

    # Create combined prompt
    combined_prompt = "\n\n".join(prompt_sections)

    if not combined_prompt.strip():
        raise HTTPException(
            status_code=400,
            detail=
            "No assets found for the specified entities. Please add assets with prompts first."
        )

    try:
        # Generate scene description using Gemini
        scene_description = gemini_service.generate_scene_description(
            combined_prompt=combined_prompt,
            model_name="gemini-2.5-flash",
            temperature=0.7,
            max_tokens=1500)

        from datetime import datetime

        response = SceneGenerationResponse(
            combined_prompt=combined_prompt,
            generated_description=scene_description,
            entity_name=entity.name,
            phase_name=phase.name,
            scenario_name=scenario_entity.name,
            style_name=style_entity.name,
            timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Failed to generate scene: {str(e)}")


# ===============================
# CAROUSEL GENERATION ENDPOINT
# ===============================


@api_router.post("/generate/carousel",
                 response_model=CarouselGenerationResponse,
                 tags=["generation"])
async def generate_carousel(request: CarouselGenerationRequest,
                            session: Session = Depends(get_session)):
    """Generate a social media carousel using an AI agent and user's idea"""

    # Fetch the agent from database
    agent = session.get(Agent, request.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    if not agent.is_active:
        raise HTTPException(status_code=400, detail="Agent is not active")

    try:
        # Generate carousel using Gemini service
        carousel_json = gemini_service.generate_carousel_sync(
            user_idea=request.idea,
            system_prompt=agent.system_prompt,
            model_name=agent.model_name,
            temperature=agent.temperature,
            max_tokens=agent.max_tokens)

        import json
        from datetime import datetime

        # Parse the JSON response from the AI
        try:
            carousel_data = json.loads(carousel_json)
            slides = carousel_data.get("slides", [])
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract content between braces
            import re
            json_match = re.search(r'\{.*\}', carousel_json, re.DOTALL)
            if json_match:
                carousel_data = json.loads(json_match.group())
                slides = carousel_data.get("slides", [])
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to parse AI response as JSON")

        # Create CarouselSlide objects
        carousel_slides = [
            CarouselSlide(title=slide.get("title", ""),
                          content=slide.get("content", "")) for slide in slides
        ]

        # Create response
        response = CarouselGenerationResponse(slides=carousel_slides,
                                              agent_name=agent.name,
                                              timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Failed to generate carousel: {str(e)}")


# ===============================
# BACKGROUND GENERATION ENDPOINT
# ===============================


@api_router.post("/generate/background",
                 response_model=BackgroundGenerationResponse,
                 tags=["generation"])
async def generate_background(request: BackgroundGenerationRequest):
    """Generate a background image for a carousel card using AI"""

    try:
        # Generate background image using Gemini service
        image_path = gemini_service.generate_background_image(
            request.text_content)

        from datetime import datetime

        # Create the full URL for the image
        image_url = f"http://localhost:8000/uploads/{os.path.basename(image_path)}"

        # Create response
        response = BackgroundGenerationResponse(image_url=image_url,
                                                timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Failed to generate background: {str(e)}")


# ===============================
# VIDEO CLIP GENERATION ENDPOINT
# ===============================


@api_router.post("/generate/video_clip",
                 response_model=VideoClipGenerationResponse,
                 tags=["generation"])
async def generate_video_clip(request: VideoClipGenerationRequest,
                              session: Session = Depends(get_session)):
    """Generate a video clip from an asset's base prompt with additional directorial instructions"""

    try:
        # 1. Fetch the original asset from the database
        asset = session.get(Asset, request.asset_id)
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")

        if not asset.is_active:
            raise HTTPException(status_code=400, detail="Asset is not active")

        # 2. Get the base prompt from the asset content
        base_prompt = asset.content

        # 3. Construct structured JSON object for video generation API
        directorial_instructions = {}
        if request.camera_movement:
            directorial_instructions[
                "camera_movement"] = request.camera_movement
        if request.angle:
            directorial_instructions["angle"] = request.angle
        if request.lighting:
            directorial_instructions["lighting"] = request.lighting
        if request.additional_instructions:
            directorial_instructions[
                "additional_instructions"] = request.additional_instructions

        structured_prompt = {
            "base_prompt": base_prompt,
            "directorial_instructions": directorial_instructions,
            "duration": request.duration or 5,
            "format": "mp4",
            "quality": "high"
        }

        # 4. Call video generation service
        video_url = await gemini_service.generate_video_clip(structured_prompt)

        from datetime import datetime

        # 5. Create response
        response = VideoClipGenerationResponse(
            video_url=video_url,
            base_prompt=base_prompt,
            structured_prompt=str(structured_prompt),
            asset_name=asset.name,
            duration=request.duration or 5,
            timestamp=datetime.utcnow())

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Failed to generate video clip: {str(e)}")


# ===============================
# SOUNDTRACK SUGGESTION ENDPOINT
# ===============================


@api_router.post("/generate/soundtrack_suggestion",
                 response_model=SoundtrackSuggestionResponse,
                 tags=["generation"])
async def suggest_soundtrack(request: SoundtrackSuggestionRequest):
    """Analyze project script and suggest soundtrack style"""

    try:
        # Use Gemini to analyze the script and suggest soundtrack
        suggestion = await gemini_service.suggest_soundtrack(
            project_script=request.project_script,
            timeline_clips=request.timeline_clips)

        from datetime import datetime

        # Create response
        response = SoundtrackSuggestionResponse(
            genre=suggestion.get("genre", "Cinematic"),
            mood=suggestion.get("mood", "Emotional"),
            tempo=suggestion.get("tempo", "Medium"),
            instruments=suggestion.get("instruments", ["Piano", "Strings"]),
            description=suggestion.get(
                "description", "A soundtrack that complements the narrative"),
            timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate soundtrack suggestion: {str(e)}")


# ===============================
# TRANSITION SCENE GENERATION ENDPOINT
# ===============================


@api_router.post("/generate/transition_scene",
                 response_model=TransitionSceneGenerationResponse,
                 tags=["generation"])
async def generate_transition_scene(request: TransitionSceneGenerationRequest):
    """Generate a transition video clip between two scenes"""

    try:
        # Generate transition scene using Gemini service
        transition_data = await gemini_service.generate_transition_scene(
            scene_1=request.scene_1_content,
            scene_2=request.scene_2_content,
            transition_style=request.transition_style,
            duration=request.duration or 2)

        from datetime import datetime

        # Create response
        response = TransitionSceneGenerationResponse(
            video_url=transition_data["video_url"],
            description=transition_data["description"],
            structured_prompt=transition_data["structured_prompt"],
            duration=request.duration or 2,
            timestamp=datetime.utcnow())

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate transition scene: {str(e)}")


# ===============================
# TIMELINE ENDPOINTS
# ===============================


@api_router.post("/timelines", response_model=TimelineRead, tags=["timelines"])
async def create_timeline(timeline: TimelineCreate,
                          session: Session = Depends(get_session)):
    """Create a new timeline"""
    db_timeline = Timeline.model_validate(timeline)
    session.add(db_timeline)
    session.commit()
    session.refresh(db_timeline)
    return db_timeline


@api_router.get("/timelines",
                response_model=List[TimelineRead],
                tags=["timelines"])
async def get_timelines(project_id: Optional[int] = None,
                        active_only: bool = True,
                        session: Session = Depends(get_session)):
    """Get all timelines, optionally filtered by project"""
    query = select(Timeline)

    if active_only:
        query = query.where(Timeline.is_active == True)

    if project_id:
        query = query.where(Timeline.project_id == project_id)

    timelines = session.exec(query).all()
    return timelines


@api_router.get("/timelines/{timeline_id}",
                response_model=TimelineWithClips,
                tags=["timelines"])
async def get_timeline(timeline_id: int,
                       session: Session = Depends(get_session)):
    """Get a specific timeline with its video clips"""
    timeline = session.get(Timeline, timeline_id)
    if not timeline:
        raise HTTPException(status_code=404, detail="Timeline not found")

    # Fetch video clips for this timeline
    clips_query = select(VideoClip).where(VideoClip.timeline_id == timeline_id,
                                          VideoClip.is_active == True)
    clips = session.exec(clips_query).all()

    # Convert to response model
    timeline_data = TimelineRead.model_validate(timeline)
    clips_data = [VideoClipRead.model_validate(clip) for clip in clips]

    return TimelineWithClips(**timeline_data.model_dump(),
                             video_clips=clips_data)


@api_router.put("/timelines/{timeline_id}",
                response_model=TimelineRead,
                tags=["timelines"])
async def update_timeline(timeline_id: int,
                          timeline_update: TimelineUpdate,
                          session: Session = Depends(get_session)):
    """Update a timeline"""
    timeline = session.get(Timeline, timeline_id)
    if not timeline:
        raise HTTPException(status_code=404, detail="Timeline not found")

    timeline_data = timeline_update.model_dump(exclude_unset=True)
    for key, value in timeline_data.items():
        setattr(timeline, key, value)

    from datetime import datetime
    timeline.updated_at = datetime.utcnow()

    session.add(timeline)
    session.commit()
    session.refresh(timeline)
    return timeline


@api_router.delete("/timelines/{timeline_id}", tags=["timelines"])
async def delete_timeline(timeline_id: int,
                          session: Session = Depends(get_session)):
    """Soft delete a timeline"""
    timeline = session.get(Timeline, timeline_id)
    if not timeline:
        raise HTTPException(status_code=404, detail="Timeline not found")

    timeline.is_active = False
    session.add(timeline)
    session.commit()
    return {"message": "Timeline deleted successfully"}


# ===============================
# VIDEO CLIP ENDPOINTS
# ===============================


@api_router.post("/video-clips",
                 response_model=VideoClipRead,
                 tags=["video-clips"])
async def create_video_clip(clip: VideoClipCreate,
                            session: Session = Depends(get_session)):
    """Create a new video clip"""
    # Verify timeline exists
    timeline = session.get(Timeline, clip.timeline_id)
    if not timeline:
        raise HTTPException(status_code=404, detail="Timeline not found")

    # Verify asset exists if provided
    if clip.asset_id:
        asset = session.get(Asset, clip.asset_id)
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")

    db_clip = VideoClip.model_validate(clip)
    session.add(db_clip)
    session.commit()
    session.refresh(db_clip)
    return db_clip


@api_router.get("/video-clips",
                response_model=List[VideoClipRead],
                tags=["video-clips"])
async def get_video_clips(timeline_id: Optional[int] = None,
                          track_number: Optional[int] = None,
                          active_only: bool = True,
                          session: Session = Depends(get_session)):
    """Get video clips, optionally filtered by timeline or track"""
    query = select(VideoClip)

    if active_only:
        query = query.where(VideoClip.is_active == True)

    if timeline_id:
        query = query.where(VideoClip.timeline_id == timeline_id)

    if track_number:
        query = query.where(VideoClip.track_number == track_number)

    # Order by track number and start time
    query = query.order_by(VideoClip.track_number, VideoClip.start_time)

    clips = session.exec(query).all()
    return clips


@api_router.get("/video-clips/{clip_id}",
                response_model=VideoClipWithAsset,
                tags=["video-clips"])
async def get_video_clip(clip_id: int,
                         session: Session = Depends(get_session)):
    """Get a specific video clip with its asset"""
    clip = session.get(VideoClip, clip_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Video clip not found")

    # Fetch associated asset if it exists
    asset = None
    if clip.asset_id:
        asset = session.get(Asset, clip.asset_id)

    clip_data = VideoClipRead.model_validate(clip)
    asset_data = AssetRead.model_validate(asset) if asset else None

    return VideoClipWithAsset(**clip_data.model_dump(), asset=asset_data)


@api_router.put("/video-clips/{clip_id}",
                response_model=VideoClipRead,
                tags=["video-clips"])
async def update_video_clip(clip_id: int,
                            clip_update: VideoClipUpdate,
                            session: Session = Depends(get_session)):
    """Update a video clip"""
    clip = session.get(VideoClip, clip_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Video clip not found")

    clip_data = clip_update.model_dump(exclude_unset=True)
    for key, value in clip_data.items():
        setattr(clip, key, value)

    from datetime import datetime
    clip.updated_at = datetime.utcnow()

    session.add(clip)
    session.commit()
    session.refresh(clip)
    return clip


@api_router.delete("/video-clips/{clip_id}", tags=["video-clips"])
async def delete_video_clip(clip_id: int,
                            session: Session = Depends(get_session)):
    """Soft delete a video clip"""
    clip = session.get(VideoClip, clip_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Video clip not found")

    clip.is_active = False
    session.add(clip)
    session.commit()
    return {"message": "Video clip deleted successfully"}


@api_router.put("/video-clips/batch",
                response_model=VideoClipBatchResponse,
                tags=["video-clips"])
async def batch_update_video_clips(batch_update: VideoClipBatchUpdate,
                                   session: Session = Depends(get_session)):
    """Batch update multiple video clips"""
    updated_clips = []
    failed_updates = []

    for clip_id in batch_update.clip_ids:
        try:
            clip = session.get(VideoClip, clip_id)
            if not clip:
                failed_updates.append({
                    "clip_id": clip_id,
                    "error": "Clip not found"
                })
                continue

            clip_data = batch_update.updates.model_dump(exclude_unset=True)
            for key, value in clip_data.items():
                setattr(clip, key, value)

            from datetime import datetime
            clip.updated_at = datetime.utcnow()

            session.add(clip)
            session.flush()  # Flush to get the updated data without committing
            updated_clips.append(VideoClipRead.model_validate(clip))

        except Exception as e:
            failed_updates.append({"clip_id": clip_id, "error": str(e)})

    session.commit()

    return VideoClipBatchResponse(updated_clips=updated_clips,
                                  failed_updates=failed_updates)


# Advanced video clip operations
@api_router.post("/video-clips/{clip_id}/duplicate",
                 response_model=VideoClipRead,
                 tags=["video-clips"])
async def duplicate_video_clip(clip_id: int,
                               track_number: Optional[int] = None,
                               start_time: Optional[float] = None,
                               session: Session = Depends(get_session)):
    """Duplicate a video clip, optionally to a different track or time"""
    original_clip = session.get(VideoClip, clip_id)
    if not original_clip:
        raise HTTPException(status_code=404, detail="Video clip not found")

    # Create duplicate with new values
    clip_data = original_clip.__dict__.copy()
    clip_data.pop('id', None)
    clip_data.pop('created_at', None)
    clip_data.pop('updated_at', None)

    # Apply overrides
    if track_number is not None:
        clip_data['track_number'] = track_number
    if start_time is not None:
        clip_data['start_time'] = start_time
        # Adjust end time to maintain duration
        duration = original_clip.end_time - original_clip.start_time
        clip_data['end_time'] = start_time + duration

    # Add " (Copy)" to the name
    clip_data['name'] = f"{original_clip.name} (Copy)"

    duplicate_clip = VideoClip(**clip_data)
    session.add(duplicate_clip)
    session.commit()
    session.refresh(duplicate_clip)
    return duplicate_clip


# ===============================
# IMAGE EDITING ENDPOINTS
# ===============================


@api_router.post("/edit/inpaint", tags=["image-editing"])
async def inpaint_image(original_image: UploadFile = File(...),
                        mask_image: UploadFile = File(...),
                        prompt: str = Form(...)):
    """
    Inpaint an image using Gemini's image generation capabilities.
    
    Args:
        original_image: The original image file
        mask_image: The mask image indicating areas to modify
        prompt: Text description of the desired changes
    
    Returns:
        JSON response with the URL of the inpainted image
    """
    try:
        # Validate file types
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}

        def get_file_extension(filename: str) -> str:
            return Path(filename).suffix.lower() if filename else ''

        original_ext = get_file_extension(original_image.filename)
        mask_ext = get_file_extension(mask_image.filename)

        if original_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=
                f"Original image must be one of: {', '.join(allowed_extensions)}"
            )

        if mask_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=
                f"Mask image must be one of: {', '.join(allowed_extensions)}")

        # Create uploads directory if it doesn't exist
        uploads_dir = Path("uploads")
        uploads_dir.mkdir(exist_ok=True)

        # Save uploaded files temporarily
        original_filename = f"original_{uuid.uuid4().hex}{original_ext}"
        mask_filename = f"mask_{uuid.uuid4().hex}{mask_ext}"

        original_path = uploads_dir / original_filename
        mask_path = uploads_dir / mask_filename

        # Write files
        with open(original_path, "wb") as f:
            content = await original_image.read()
            f.write(content)

        with open(mask_path, "wb") as f:
            content = await mask_image.read()
            f.write(content)

        # Validate prompt
        if not prompt.strip():
            raise HTTPException(status_code=400,
                                detail="Prompt cannot be empty")

        if len(prompt) > 1000:
            raise HTTPException(status_code=400,
                                detail="Prompt too long (max 1000 characters)")

        # Generate inpainted image
        try:
            result_url = await gemini_service.inpaint_image(
                str(original_path), str(mask_path), prompt)

            # Clean up temporary files
            try:
                original_path.unlink()
                mask_path.unlink()
            except Exception as e:
                print(f"Warning: Failed to clean up temporary files: {e}")

            return {
                "success": True,
                "image_url": result_url,
                "prompt": prompt,
                "message": "Image inpainted successfully"
            }

        except Exception as e:
            # Clean up temporary files on error
            try:
                original_path.unlink(missing_ok=True)
                mask_path.unlink(missing_ok=True)
            except Exception:
                pass

            raise HTTPException(status_code=500,
                                detail=f"Inpainting failed: {str(e)}")

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Internal server error: {str(e)}")


# Mount the API router at /api prefix
app.include_router(api_router, prefix="/api")


# Catch-all route for SPA - must be last!
@app.get("/{path:path}", include_in_schema=False)
async def serve_spa_catchall(path: str):
    """Catch-all route to serve React SPA for client-side routing"""
    global _frontend_dist_path

    # Avoid serving API routes AND ASSETS through this handler
    if path.startswith(("api", "assets")):
        raise HTTPException(status_code=404, detail="Endpoint not found")

    # Use the same robust path resolution as the root route
    if _frontend_dist_path is None:
        # Find the frontend dist directory
        current_file = Path(__file__).resolve()
        possible_paths = [
            Path("../dist").resolve(
            ),  # For deployment (from backend/ to root dist)
            Path("../frontend/dist").resolve(
            ),  # Development: from backend/ to frontend/dist  
            Path("frontend/dist").resolve(),  # From project root - development
            Path("./dist").resolve(),  # Alternative deployment path
        ]

        for path_option in possible_paths:
            if path_option.exists() and (path_option / "index.html").exists():
                _frontend_dist_path = path_option
                break

    if _frontend_dist_path and (_frontend_dist_path / "index.html").exists():
        return FileResponse(str(_frontend_dist_path / "index.html"))
    else:
        raise HTTPException(status_code=404,
                            detail="Frontend build files not found")
