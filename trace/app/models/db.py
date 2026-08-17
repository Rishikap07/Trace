from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.storage.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")  # admin or user
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    builds = relationship("Build", back_populates="project", cascade="all, delete-orphan")

class Build(Base):
    __tablename__ = "builds"
    id = Column(Integer, primary_key=True, index=True)
    build_identifier = Column(String, unique=True, index=True, nullable=False) # e.g. project_name#123
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"))
    branch = Column(String, nullable=False)
    commit_id = Column(String, nullable=False)
    status = Column(String, index=True, nullable=False) # pass, fail, running, aborted
    duration_sec = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    trigger_type = Column(String, default="manual") # manual, jenkins
    jenkins_build_number = Column(Integer, nullable=True)
    
    project = relationship("Project", back_populates="builds")
    logs = relationship("Log", back_populates="build", uselist=False, cascade="all, delete-orphan")

class Log(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, index=True)
    build_id = Column(Integer, ForeignKey("builds.id", ondelete="CASCADE"))
    raw_content = Column(Text, nullable=True)
    parsed_json = Column(JSON, nullable=True)
    
    build = relationship("Build", back_populates="logs")
    features = relationship("Feature", back_populates="log", uselist=False, cascade="all, delete-orphan")
    prediction = relationship("Prediction", back_populates="log", uselist=False, cascade="all, delete-orphan")
    ai_summary = relationship("AISummary", back_populates="log", uselist=False, cascade="all, delete-orphan")
    embedding = relationship("Embedding", back_populates="log", uselist=False, cascade="all, delete-orphan")

class Feature(Base):
    __tablename__ = "features"
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(Integer, ForeignKey("logs.id", ondelete="CASCADE"))
    error_frequency = Column(Integer, default=0)
    keywords = Column(JSON, nullable=True) # List of key terms found
    stack_depth = Column(Integer, default=0)
    timeout_count = Column(Integer, default=0)
    retry_count = Column(Integer, default=0)
    http_status_codes = Column(JSON, nullable=True) # List of status codes
    memory_usage_mb = Column(Float, nullable=True)
    cpu_usage_pct = Column(Float, nullable=True)
    execution_time = Column(Float, nullable=True)
    pipeline_stage = Column(String, nullable=True)
    failure_pattern = Column(String, nullable=True)
    
    log = relationship("Log", back_populates="features")

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(Integer, ForeignKey("logs.id", ondelete="CASCADE"))
    model_name = Column(String, nullable=False, default="Random Forest")
    predicted_class = Column(String, nullable=False) # e.g. Timeout Failure, network failure, etc.
    confidence = Column(Float, nullable=False)
    probabilities = Column(JSON, nullable=True) # Map of class -> prob
    feature_importance = Column(JSON, nullable=True) # Map of feature -> weight
    accuracy = Column(Float, default=0.92)
    precision = Column(Float, default=0.90)
    recall = Column(Float, default=0.89)
    f1_score = Column(Float, default=0.895)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    log = relationship("Log", back_populates="prediction")

class AISummary(Base):
    __tablename__ = "ai_summaries"
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(Integer, ForeignKey("logs.id", ondelete="CASCADE"))
    model_name = Column(String, nullable=False, default="gpt-4o")
    executive_summary = Column(Text, nullable=False)
    technical_summary = Column(Text, nullable=False)
    root_cause = Column(Text, nullable=False)
    recommended_fix = Column(Text, nullable=False)
    preventive_action = Column(Text, nullable=False)
    severity_level = Column(String, default="HIGH") # LOW, MEDIUM, HIGH, CRITICAL
    estimated_resolution_time = Column(String, default="30m")
    markdown_content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    log = relationship("Log", back_populates="ai_summary")

class Embedding(Base):
    __tablename__ = "embeddings"
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(Integer, ForeignKey("logs.id", ondelete="CASCADE"))
    embedding_vector = Column(JSON, nullable=False) # Vector floats representation
    
    log = relationship("Log", back_populates="embedding")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    type = Column(String, nullable=False) # build_started, build_completed, build_failed, ai_summary, ml_completed
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Setting(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    theme = Column(String, default="dark")
    ml_model_selection = Column(String, default="Random Forest")
    auto_refresh_interval = Column(Integer, default=5) # seconds
    jenkins_url = Column(String, nullable=True)
    jenkins_username = Column(String, nullable=True)
    jenkins_token = Column(String, nullable=True)
    openai_api_key = Column(String, nullable=True)
    ollama_url = Column(String, default="http://localhost:11434")
    ollama_model = Column(String, default="llama3")
    created_at = Column(DateTime, default=datetime.utcnow)
