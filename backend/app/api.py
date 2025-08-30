from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List

from .database import create_db_and_tables, get_session
from .models import (
    Entity, Phase, Asset, Agent,
    EntityCreate, EntityRead, EntityWithPhases, EntityWithAssets,
    PhaseCreate, PhaseRead, PhaseWithAssets,
    AssetCreate, AssetRead,
    AgentCreate, AgentRead,
    ScriptGenerationRequest, ScriptGenerationResponse,
    EntityType, AssetType
)
from .gemini_service import gemini_service

app = FastAPI(
    title="Creative Asset Management API", 
    version="1.0.0",
    description="API for managing creative entities, phases, and assets"
)

# Create database tables on startup
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# CORS configuration for Replit
origins = [
    "http://localhost:5173",
    "https://*.replit.dev",
    "https://*.repl.co",
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Root and health endpoints
@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to Creative Asset Management API!"}

@app.get("/api/health", tags=["health"])
async def health_check():
    return {"status": "healthy", "database": "connected"}


# ===============================
# ENTITY ENDPOINTS
# ===============================

@app.post("/api/entities", response_model=EntityRead, tags=["entities"])
async def create_entity(entity: EntityCreate, session: Session = Depends(get_session)):
    """Create a new entity (character, style, etc.)"""
    db_entity = Entity.model_validate(entity)
    session.add(db_entity)
    session.commit()
    session.refresh(db_entity)
    return db_entity

@app.get("/api/entities", response_model=List[EntityRead], tags=["entities"])
async def get_entities(
    entity_type: EntityType = None,
    active_only: bool = True,
    session: Session = Depends(get_session)
):
    """Get all entities with optional filtering"""
    query = select(Entity)
    
    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
    if active_only:
        query = query.where(Entity.is_active == True)
    
    entities = session.exec(query).all()
    return entities

@app.get("/api/entities/{entity_id}", response_model=EntityRead, tags=["entities"])
async def get_entity(entity_id: int, session: Session = Depends(get_session)):
    """Get a specific entity by ID"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@app.get("/api/entities/{entity_id}/with-phases", response_model=EntityWithPhases, tags=["entities"])
async def get_entity_with_phases(entity_id: int, session: Session = Depends(get_session)):
    """Get entity with all its phases"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@app.get("/api/entities/{entity_id}/with-assets", response_model=EntityWithAssets, tags=["entities"])
async def get_entity_with_assets(entity_id: int, session: Session = Depends(get_session)):
    """Get entity with all its assets"""
    entity = session.get(Entity, entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@app.put("/api/entities/{entity_id}", response_model=EntityRead, tags=["entities"])
async def update_entity(
    entity_id: int, 
    entity_update: EntityCreate, 
    session: Session = Depends(get_session)
):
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

@app.delete("/api/entities/{entity_id}", tags=["entities"])
async def delete_entity(entity_id: int, session: Session = Depends(get_session)):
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

@app.post("/api/phases", response_model=PhaseRead, tags=["phases"])
async def create_phase(phase: PhaseCreate, session: Session = Depends(get_session)):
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

@app.get("/api/phases", response_model=List[PhaseRead], tags=["phases"])
async def get_phases(
    entity_id: int = None,
    active_only: bool = True,
    session: Session = Depends(get_session)
):
    """Get phases with optional filtering by entity"""
    query = select(Phase)
    
    if entity_id:
        query = query.where(Phase.entity_id == entity_id)
    if active_only:
        query = query.where(Phase.is_active == True)
    
    query = query.order_by(Phase.order_index)
    phases = session.exec(query).all()
    return phases

@app.get("/api/phases/{phase_id}", response_model=PhaseRead, tags=["phases"])
async def get_phase(phase_id: int, session: Session = Depends(get_session)):
    """Get a specific phase by ID"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return phase

@app.get("/api/phases/{phase_id}/with-assets", response_model=PhaseWithAssets, tags=["phases"])
async def get_phase_with_assets(phase_id: int, session: Session = Depends(get_session)):
    """Get phase with all its assets"""
    phase = session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    return phase

@app.put("/api/phases/{phase_id}", response_model=PhaseRead, tags=["phases"])
async def update_phase(
    phase_id: int,
    phase_update: PhaseCreate,
    session: Session = Depends(get_session)
):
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

@app.delete("/api/phases/{phase_id}", tags=["phases"])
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

@app.post("/api/assets", response_model=AssetRead, tags=["assets"])
async def create_asset(asset: AssetCreate, session: Session = Depends(get_session)):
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
            raise HTTPException(status_code=400, detail="Phase does not belong to the specified entity")
    
    db_asset = Asset.model_validate(asset)
    session.add(db_asset)
    session.commit()
    session.refresh(db_asset)
    return db_asset

@app.get("/api/assets", response_model=List[AssetRead], tags=["assets"])
async def get_assets(
    entity_id: int = None,
    phase_id: int = None,
    asset_type: AssetType = None,
    active_only: bool = True,
    session: Session = Depends(get_session)
):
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

@app.get("/api/assets/{asset_id}", response_model=AssetRead, tags=["assets"])
async def get_asset(asset_id: int, session: Session = Depends(get_session)):
    """Get a specific asset by ID"""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

@app.put("/api/assets/{asset_id}", response_model=AssetRead, tags=["assets"])
async def update_asset(
    asset_id: int,
    asset_update: AssetCreate,
    session: Session = Depends(get_session)
):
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

@app.delete("/api/assets/{asset_id}", tags=["assets"])
async def delete_asset(asset_id: int, session: Session = Depends(get_session)):
    """Soft delete an asset"""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    asset.is_active = False
    session.add(asset)
    session.commit()
    return {"message": "Asset deleted successfully"}


# ===============================
# AGENT ENDPOINTS
# ===============================

@app.post("/api/agents", response_model=AgentRead, tags=["agents"])
async def create_agent(agent: AgentCreate, session: Session = Depends(get_session)):
    """Create a new AI agent with system prompt"""
    db_agent = Agent.model_validate(agent)
    session.add(db_agent)
    session.commit()
    session.refresh(db_agent)
    return db_agent

@app.get("/api/agents", response_model=List[AgentRead], tags=["agents"])
async def get_agents(
    active_only: bool = True,
    session: Session = Depends(get_session)
):
    """Get all agents"""
    query = select(Agent)
    
    if active_only:
        query = query.where(Agent.is_active == True)
    
    agents = session.exec(query).all()
    return agents

@app.get("/api/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
async def get_agent(agent_id: int, session: Session = Depends(get_session)):
    """Get a specific agent by ID"""
    agent = session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent

@app.put("/api/agents/{agent_id}", response_model=AgentRead, tags=["agents"])
async def update_agent(
    agent_id: int,
    agent_update: AgentCreate,
    session: Session = Depends(get_session)
):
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

@app.delete("/api/agents/{agent_id}", tags=["agents"])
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
# SCRIPT GENERATION ENDPOINT
# ===============================

@app.post("/api/generate/roteiro", response_model=ScriptGenerationResponse, tags=["generation"])
async def generate_roteiro(
    request: ScriptGenerationRequest,
    session: Session = Depends(get_session)
):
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
            max_tokens=agent.max_tokens
        )
        
        from datetime import datetime
        
        response = ScriptGenerationResponse(
            script=script,
            agent_name=agent.name,
            timestamp=datetime.utcnow()
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to generate script: {str(e)}"
        )