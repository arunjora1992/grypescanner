from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# Auth schemas
class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "user"

class UserResponse(BaseModel):
    username: str
    role: str
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Target schema
class Target(BaseModel):
    host: str
    username: str
    password: str
    sudo_password: Optional[str] = None

# Task schemas
class TaskCreate(BaseModel):
    prefix: str
    targets: List[Target]

class TaskResponse(BaseModel):
    id: str
    created_at: datetime
    created_by: str
    prefix: str
    status: str
    target_count: int
    meta: Optional[Dict[str, Any]] = None

class TaskDetail(BaseModel):
    id: str
    created_at: datetime
    created_by: str
    prefix: str
    status: str
    targets: List[Target]
    meta: Optional[Dict[str, Any]] = None

# Event schema
class Event(BaseModel):
    ts: int
    level: str
    message: str

# Vulnerability schema
class Vulnerability(BaseModel):
    host: str
    package: str
    version: str
    fix_version: str
    cve: str
    severity: str
    published: str

# Settings schema
class Settings(BaseModel):
    bg_color: str = "#0b1220"
    logo_path: Optional[str] = None
    kibana_url: Optional[str] = None

# Stats schema
class Stats(BaseModel):
    total_scans: int
    active_scans: int
    total_vulnerabilities: int
    critical_count: int
    high_count: int
    medium_count: int
