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
    BRANDING_KIT = "branding_kit"


class AssetType(str, Enum):
    PROMPT = "prompt"
    REFERENCE_IMAGE = "reference_image"
    CONCEPT_ART = "concept_art"
    FINAL_ASSET = "final_asset"
    IMAGE = "image"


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


# Project model - for creative projects combining multiple entities
class Project(BaseModel, table=True):
    name: str = Field(index=True)
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None  # URL or path to project thumbnail
    status: str = Field(default="active")  # active, completed, archived
    is_active: bool = Field(default=True)


# Agent model - for storing AI agents with system prompts
class Agent(BaseModel, table=True):
    name: str = Field(index=True)
    description: Optional[str] = None
    specialty: Optional[str] = None  # Agent's area of expertise
    image_url: Optional[str] = None  # Agent's avatar/profile image
    system_prompt: str  # The system prompt for this agent
    model_name: str = Field(default="gemini-2.5-flash")  # Default Gemini model
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)  # Model temperature
    max_tokens: Optional[int] = Field(default=None, gt=0)  # Max response tokens
    is_active: bool = Field(default=True)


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


# Agent Pydantic models
class AgentCreate(SQLModel):
    name: str
    description: Optional[str] = None
    specialty: Optional[str] = None
    image_url: Optional[str] = None
    system_prompt: str
    model_name: str = "gemini-2.5-flash"
    temperature: float = 0.7
    max_tokens: Optional[int] = None


class AgentRead(SQLModel):
    id: int
    name: str
    description: Optional[str] = None
    specialty: Optional[str] = None
    image_url: Optional[str] = None
    system_prompt: str
    model_name: str
    temperature: float
    max_tokens: Optional[int] = None
    is_active: bool
    created_at: datetime


# Script generation models
class ScriptGenerationRequest(SQLModel):
    idea: str
    agent_id: int


class ScriptGenerationResponse(SQLModel):
    script: str
    agent_name: str
    timestamp: datetime


# Scene generation models
class SceneGenerationRequest(SQLModel):
    entity_id: int = Field(description="ID of the main entity (e.g., character)")
    phase_id: int = Field(description="ID of the phase (e.g., young version)")
    scenario_entity_id: int = Field(description="ID of the scenario/environment entity")
    style_entity_id: int = Field(description="ID of the style entity")


class SceneGenerationResponse(SQLModel):
    combined_prompt: str = Field(description="The combined prompt from all assets")
    generated_description: str = Field(description="AI-generated scene description")
    entity_name: str = Field(description="Name of the main entity")
    phase_name: str = Field(description="Name of the phase")
    scenario_name: str = Field(description="Name of the scenario")
    style_name: str = Field(description="Name of the style")
    timestamp: datetime = Field(description="When the scene was generated")


# Carousel generation models
class CarouselSlide(SQLModel):
    title: str = Field(description="Title of the carousel slide")
    content: str = Field(description="Content text for the carousel slide")


class CarouselGenerationRequest(SQLModel):
    idea: str = Field(description="User's idea for the carousel content")
    agent_id: int = Field(description="ID of the AI agent to use for generation")


class CarouselGenerationResponse(SQLModel):
    slides: List[CarouselSlide] = Field(description="Array of carousel slides")
    agent_name: str = Field(description="Name of the agent used for generation")
    timestamp: datetime = Field(description="When the carousel was generated")


# Project Pydantic models
class ProjectCreate(SQLModel):
    name: str
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    status: str = "active"


class ProjectRead(SQLModel):
    id: int
    name: str
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    status: str
    is_active: bool
    created_at: datetime


# Background generation models
class BackgroundGenerationRequest(SQLModel):
    text_content: str = Field(description="Text content to generate background for")


class BackgroundGenerationResponse(SQLModel):
    image_url: str = Field(description="URL to the generated background image")
    timestamp: datetime = Field(description="When the background was generated")


# Video clip generation models
class VideoClipGenerationRequest(SQLModel):
    asset_id: int = Field(description="ID of the asset containing the base prompt")
    camera_movement: Optional[str] = Field(default=None, description="Camera movement instructions (e.g., 'zoom in', 'pan left')")
    angle: Optional[str] = Field(default=None, description="Camera angle instructions (e.g., 'wide shot', 'close-up')")
    lighting: Optional[str] = Field(default=None, description="Lighting instructions (e.g., 'golden hour', 'dramatic shadows')")
    duration: Optional[int] = Field(default=5, description="Duration of the video in seconds", ge=1, le=30)
    additional_instructions: Optional[str] = Field(default=None, description="Additional directorial instructions")


class VideoClipGenerationResponse(SQLModel):
    video_url: str = Field(description="URL to the generated MP4 video clip")
    base_prompt: str = Field(description="The original base prompt from the asset")
    structured_prompt: str = Field(description="The final structured prompt sent to the video API")
    asset_name: str = Field(description="Name of the source asset")
    duration: int = Field(description="Duration of the generated video in seconds")
    timestamp: datetime = Field(description="When the video clip was generated")


# Soundtrack suggestion models
class TimelineClip(SQLModel):
    name: str = Field(description="Name of the clip")
    track: str = Field(description="Track name the clip is on")


class SoundtrackSuggestionRequest(SQLModel):
    project_script: str = Field(description="Combined script content from all storyboard assets")
    timeline_clips: List[TimelineClip] = Field(default=[], description="Current clips in the timeline")


class SoundtrackSuggestionResponse(SQLModel):
    genre: str = Field(description="Suggested music genre")
    mood: str = Field(description="Suggested mood/atmosphere")
    tempo: str = Field(description="Suggested tempo (e.g., 'slow', 'medium', 'fast', 'BPM range')")
    instruments: List[str] = Field(description="Suggested instruments/sounds")
    description: str = Field(description="Detailed description of the suggested soundtrack style")
    timestamp: datetime = Field(description="When the suggestion was generated")


# Transition scene generation models
class TransitionSceneGenerationRequest(SQLModel):
    scene_1_content: str = Field(description="Content/description of the first scene")
    scene_2_content: str = Field(description="Content/description of the second scene")
    transition_style: str = Field(default="smooth", description="Style of transition (e.g., 'smooth', 'fade', 'cut', 'morph')")
    duration: Optional[int] = Field(default=2, description="Duration of the transition in seconds", ge=1, le=10)


class TransitionSceneGenerationResponse(SQLModel):
    video_url: str = Field(description="URL to the generated transition video clip")
    description: str = Field(description="AI-generated description of the transition scene")
    structured_prompt: str = Field(description="The prompt used to generate the transition")
    duration: int = Field(description="Duration of the generated transition in seconds")
    timestamp: datetime = Field(description="When the transition was generated")