from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from enum import Enum


# Enums for better type safety
class EntityType(str, Enum):
    CHARACTER = "character"
    STYLE = "style"
    ENVIRONMENT = "environment"
    OBJECT = "object"


class AssetType(str, Enum):
    PROMPT = "prompt"
    REFERENCE_IMAGE = "reference_image"
    CONCEPT_ART = "concept_art"
    FINAL_ASSET = "final_asset"


# Base classes for common fields
class BaseModel(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)


# Entity model - for Characters, Styles, etc.
class Entity(BaseModel, table=True):
    name: str = Field(index=True)
    entity_type: EntityType = Field(index=True)
    description: Optional[str] = None
    tags: Optional[str] = None  # JSON string of tags
    is_active: bool = Field(default=True)
    
    # Relationships
    phases: List["Phase"] = Relationship(back_populates="entity")
    assets: List["Asset"] = Relationship(back_populates="entity")


# Phase model - for different phases like 'Character_Young'
class Phase(BaseModel, table=True):
    name: str = Field(index=True)
    description: Optional[str] = None
    entity_id: int = Field(foreign_key="entity.id")
    order_index: int = Field(default=0)  # For ordering phases
    is_active: bool = Field(default=True)
    
    # Relationships
    entity: Entity = Relationship(back_populates="phases")
    assets: List["Asset"] = Relationship(back_populates="phase")


# Asset model - for storing prompts and references
class Asset(BaseModel, table=True):
    name: str = Field(index=True)
    asset_type: AssetType = Field(index=True)
    content: str  # The actual prompt text or file path for images
    file_path: Optional[str] = None  # For reference images and files
    asset_metadata: Optional[str] = None  # JSON string for additional metadata
    is_active: bool = Field(default=True)
    
    # Foreign keys
    entity_id: int = Field(foreign_key="entity.id")
    phase_id: Optional[int] = Field(default=None, foreign_key="phase.id")
    
    # Relationships
    entity: Entity = Relationship(back_populates="assets")
    phase: Optional[Phase] = Relationship(back_populates="assets")


# Pydantic models for API responses (without table=True)
class EntityCreate(SQLModel):
    name: str
    entity_type: EntityType
    description: Optional[str] = None
    tags: Optional[str] = None


class EntityRead(SQLModel):
    id: int
    name: str
    entity_type: EntityType
    description: Optional[str] = None
    tags: Optional[str] = None
    is_active: bool
    created_at: datetime


class PhaseCreate(SQLModel):
    name: str
    description: Optional[str] = None
    entity_id: int
    order_index: int = 0


class PhaseRead(SQLModel):
    id: int
    name: str
    description: Optional[str] = None
    entity_id: int
    order_index: int
    is_active: bool
    created_at: datetime


class AssetCreate(SQLModel):
    name: str
    asset_type: AssetType
    content: str
    file_path: Optional[str] = None
    asset_metadata: Optional[str] = None
    entity_id: int
    phase_id: Optional[int] = None


class AssetRead(SQLModel):
    id: int
    name: str
    asset_type: AssetType
    content: str
    file_path: Optional[str] = None
    asset_metadata: Optional[str] = None
    entity_id: int
    phase_id: Optional[int] = None
    is_active: bool
    created_at: datetime


# Extended read models with relationships
class EntityWithPhases(EntityRead):
    phases: List[PhaseRead] = []


class EntityWithAssets(EntityRead):
    assets: List[AssetRead] = []


class PhaseWithAssets(PhaseRead):
    assets: List[AssetRead] = []