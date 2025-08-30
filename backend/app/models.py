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
    
    # Relationships
    timelines: List["Timeline"] = Relationship(back_populates="project")


# Timeline model - for organizing video clips in sequences
class Timeline(BaseModel, table=True):
    name: str = Field(index=True)
    description: Optional[str] = None
    project_id: Optional[int] = Field(default=None, foreign_key="project.id")
    duration: Optional[float] = Field(default=0.0, description="Total timeline duration in seconds")
    frame_rate: float = Field(default=24.0, description="Timeline frame rate (fps)")
    resolution_width: int = Field(default=1920, description="Timeline resolution width")
    resolution_height: int = Field(default=1080, description="Timeline resolution height")
    is_active: bool = Field(default=True)
    
    # Relationships
    project: Optional["Project"] = Relationship(back_populates="timelines")
    video_clips: List["VideoClip"] = Relationship(back_populates="timeline")


# VideoClip model - for storing video clips with advanced properties
class VideoClip(BaseModel, table=True):
    name: str = Field(index=True)
    timeline_id: int = Field(foreign_key="timeline.id")
    asset_id: Optional[int] = Field(default=None, foreign_key="asset.id", description="Reference to source asset")
    
    # Timeline positioning
    track_number: int = Field(default=1, description="Track number (1, 2, 3, etc.)")
    start_time: float = Field(default=0.0, description="Start time on timeline in seconds")
    end_time: float = Field(default=0.0, description="End time on timeline in seconds")
    
    # Advanced editing properties
    trim_start: float = Field(default=0.0, description="Trim start time in seconds from original clip")
    trim_end: float = Field(default=0.0, description="Trim end time in seconds from original clip")
    speed: float = Field(default=1.0, description="Playback speed multiplier (0.5 = half speed, 2.0 = double speed)")
    
    # Visual properties
    opacity: float = Field(default=1.0, ge=0.0, le=1.0, description="Clip opacity (0.0 to 1.0)")
    volume: float = Field(default=1.0, ge=0.0, le=2.0, description="Audio volume multiplier")
    
    # JSON fields for complex data
    filters: Optional[str] = Field(default=None, description="JSON string of applied filters")
    keyframes: Optional[str] = Field(default=None, description="JSON string of keyframe animation data")
    transform: Optional[str] = Field(default=None, description="JSON string of transform properties (position, scale, rotation)")
    
    # File references
    source_url: Optional[str] = Field(default=None, description="URL to the source video file")
    thumbnail_url: Optional[str] = Field(default=None, description="URL to clip thumbnail")
    
    # Metadata
    original_duration: Optional[float] = Field(default=None, description="Original clip duration in seconds")
    file_format: Optional[str] = Field(default="mp4", description="Video file format")
    is_active: bool = Field(default=True)
    
    # Relationships  
    timeline: "Timeline" = Relationship(back_populates="video_clips")
    asset: Optional["Asset"] = Relationship()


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


# Timeline Pydantic models
class TimelineCreate(SQLModel):
    name: str
    description: Optional[str] = None
    project_id: Optional[int] = None
    duration: Optional[float] = 0.0
    frame_rate: float = 24.0
    resolution_width: int = 1920
    resolution_height: int = 1080


class TimelineUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[float] = None
    frame_rate: Optional[float] = None
    resolution_width: Optional[int] = None
    resolution_height: Optional[int] = None


class TimelineRead(SQLModel):
    id: int
    name: str
    description: Optional[str] = None
    project_id: Optional[int] = None
    duration: Optional[float] = None
    frame_rate: float
    resolution_width: int
    resolution_height: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


class TimelineWithClips(TimelineRead):
    video_clips: List["VideoClipRead"] = []


# VideoClip Pydantic models
class VideoClipCreate(SQLModel):
    name: str
    timeline_id: int
    asset_id: Optional[int] = None
    track_number: int = 1
    start_time: float = 0.0
    end_time: float = 0.0
    trim_start: float = 0.0
    trim_end: float = 0.0
    speed: float = 1.0
    opacity: float = 1.0
    volume: float = 1.0
    filters: Optional[str] = None
    keyframes: Optional[str] = None
    transform: Optional[str] = None
    source_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    original_duration: Optional[float] = None
    file_format: Optional[str] = "mp4"


class VideoClipUpdate(SQLModel):
    name: Optional[str] = None
    track_number: Optional[int] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    trim_start: Optional[float] = None
    trim_end: Optional[float] = None
    speed: Optional[float] = None
    opacity: Optional[float] = None
    volume: Optional[float] = None
    filters: Optional[str] = None
    keyframes: Optional[str] = None
    transform: Optional[str] = None
    source_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    original_duration: Optional[float] = None
    file_format: Optional[str] = None


class VideoClipRead(SQLModel):
    id: int
    name: str
    timeline_id: int
    asset_id: Optional[int] = None
    track_number: int
    start_time: float
    end_time: float
    trim_start: float
    trim_end: float
    speed: float
    opacity: float
    volume: float
    filters: Optional[str] = None
    keyframes: Optional[str] = None
    transform: Optional[str] = None
    source_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    original_duration: Optional[float] = None
    file_format: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


class VideoClipWithAsset(VideoClipRead):
    asset: Optional[AssetRead] = None


# Batch operations for VideoClips
class VideoClipBatchUpdate(SQLModel):
    clip_ids: List[int]
    updates: VideoClipUpdate


class VideoClipBatchResponse(SQLModel):
    updated_clips: List[VideoClipRead]
    failed_updates: List[dict] = []