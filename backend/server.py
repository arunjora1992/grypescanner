from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from datetime import datetime, timedelta, timezone
from typing import List, Optional
import logging
import json
import os
import time
from pathlib import Path

from config import settings
from database import connect_to_mongo, close_mongo_connection, get_database
from auth_utils import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_active_user
)
from schemas import (
    UserLogin, UserCreate, UserResponse, Token,
    TaskCreate, TaskResponse, TaskDetail, Event,
    Vulnerability, Settings as SettingsSchema, Stats
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="Grype Scanner API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=settings.CORS_ORIGINS.split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup and shutdown events
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()
    # Ensure admin user exists
    db = await get_database()
    admin_user = await db.users.find_one({"username": settings.ADMIN_USER})
    if not admin_user:
        admin_doc = {
            "username": settings.ADMIN_USER,
            "password_hash": get_password_hash(settings.ADMIN_PASSWORD),
            "role": "admin",
            "created_at": datetime.now(timezone.utc)
        }
        await db.users.insert_one(admin_doc)
        logger.info(f"Created admin user: {settings.ADMIN_USER}")

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

# Health check
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}

# ===== Authentication Routes =====

@app.post("/api/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    db = await get_database()
    user = await db.users.find_one({"username": credentials.username})
    
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": user["username"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "username": user["username"],
            "role": user["role"],
            "created_at": user["created_at"]
        }
    }

@app.post("/api/auth/logout")
async def logout(current_user: dict = Depends(get_current_active_user)):
    return {"message": "Logged out successfully"}

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_active_user)):
    return current_user

# ===== User Management Routes =====

@app.get("/api/users", response_model=List[UserResponse])
async def list_users(current_user: dict = Depends(get_current_active_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    db = await get_database()
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).to_list(100)
    return users

@app.post("/api/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    current_user: dict = Depends(get_current_active_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    db = await get_database()
    existing_user = await db.users.find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    user_doc = {
        "username": user_data.username,
        "password_hash": get_password_hash(user_data.password),
        "role": user_data.role,
        "created_at": datetime.now(timezone.utc)
    }
    await db.users.insert_one(user_doc)
    
    return {
        "username": user_doc["username"],
        "role": user_doc["role"],
        "created_at": user_doc["created_at"]
    }

@app.delete("/api/users/{username}")
async def delete_user(
    username: str,
    current_user: dict = Depends(get_current_active_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    if username == current_user["username"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    db = await get_database()
    result = await db.users.delete_one({"username": username})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# ===== Dashboard Stats =====

@app.get("/api/stats", response_model=Stats)
async def get_stats(current_user: dict = Depends(get_current_active_user)):
    db = await get_database()
    
    total_scans = await db.tasks.count_documents({})
    active_scans = await db.tasks.count_documents({"status": {"$in": ["queued", "running"]}})
    
    # Count vulnerabilities from all completed tasks
    tasks = await db.tasks.find({"status": "finished"}, {"meta": 1}).to_list(1000)
    
    total_vulns = 0
    critical = 0
    high = 0
    medium = 0
    
    for task in tasks:
        meta = task.get("meta", {})
        severity_total = meta.get("severity_total", {})
        total_vulns += sum(severity_total.values())
        critical += severity_total.get("Critical", 0)
        high += severity_total.get("High", 0)
        medium += severity_total.get("Medium", 0)
    
    return {
        "total_scans": total_scans,
        "active_scans": active_scans,
        "total_vulnerabilities": total_vulns,
        "critical_count": critical,
        "high_count": high,
        "medium_count": medium
    }

# ===== Task Routes =====

@app.get("/api/tasks", response_model=List[TaskResponse])
async def list_tasks(
    limit: int = 100,
    current_user: dict = Depends(get_current_active_user)
):
    db = await get_database()
    tasks = await db.tasks.find({}, {"_id": 0}).sort("created_at", -1).limit(limit).to_list(limit)
    
    result = []
    for task in tasks:
        result.append({
            "id": task["id"],
            "created_at": task["created_at"],
            "created_by": task["created_by"],
            "prefix": task["prefix"],
            "status": task["status"],
            "target_count": len(task["targets"]),
            "meta": task.get("meta")
        })
    
    return result

@app.post("/api/tasks", response_model=TaskResponse)
async def create_task(
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_active_user)
):
    if not task_data.targets:
        raise HTTPException(status_code=400, detail="At least one target required")
    
    task_id = str(int(time.time() * 1000))
    
    task_doc = {
        "id": task_id,
        "created_at": datetime.now(timezone.utc),
        "created_by": current_user["username"],
        "prefix": task_data.prefix,
        "targets": [t.model_dump() for t in task_data.targets],
        "status": "queued",
        "meta": None
    }
    
    db = await get_database()
    await db.tasks.insert_one(task_doc)
    
    # Queue the scan task
    from worker import scan_task
    scan_task.delay(task_id)
    
    return {
        "id": task_id,
        "created_at": task_doc["created_at"],
        "created_by": task_doc["created_by"],
        "prefix": task_doc["prefix"],
        "status": task_doc["status"],
        "target_count": len(task_data.targets),
        "meta": None
    }

@app.get("/api/tasks/{task_id}", response_model=TaskDetail)
async def get_task(
    task_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    db = await get_database()
    task = await db.tasks.find_one({"id": task_id}, {"_id": 0})
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task

@app.get("/api/tasks/{task_id}/events", response_model=List[Event])
async def get_task_events(
    task_id: str,
    since: Optional[int] = None,
    current_user: dict = Depends(get_current_active_user)
):
    db = await get_database()
    
    query = {"task_id": task_id}
    if since:
        query["ts"] = {"$gt": since}
    
    events = await db.task_events.find(query, {"_id": 0}).sort("ts", 1).limit(800).to_list(800)
    return events

@app.get("/api/tasks/{task_id}/vulns")
async def get_task_vulnerabilities(
    task_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    db = await get_database()
    task = await db.tasks.find_one({"id": task_id}, {"_id": 0})
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    meta = task.get("meta", {})
    all_rows = []
    
    for r in meta.get("results", []):
        if not r.get("ok"):
            continue
        
        csv_path = r.get("csv")
        if not csv_path:
            continue
        
        full_path = settings.WORK_DIR / csv_path
        if full_path.exists():
            try:
                import pandas as pd
                df = pd.read_csv(full_path)
                for _, row in df.iterrows():
                    all_rows.append({
                        "host": r.get("host"),
                        "package": str(row.get("package", "")),
                        "version": str(row.get("version", "")),
                        "fix_version": str(row.get("fix_version", "")),
                        "cve": str(row.get("cve", "")),
                        "severity": str(row.get("severity", "")),
                        "published": str(row.get("published", ""))
                    })
            except Exception as e:
                logger.error(f"Error reading CSV {csv_path}: {e}")
    
    return {"rows": all_rows[:10000], "count": len(all_rows)}

@app.get("/api/tasks/{task_id}/download/{filename}")
async def download_task_file(
    task_id: str,
    filename: str,
    current_user: dict = Depends(get_current_active_user)
):
    file_path = settings.WORK_DIR / task_id / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path, filename=filename)

# ===== Settings Routes =====

@app.get("/api/settings", response_model=SettingsSchema)
async def get_settings(current_user: dict = Depends(get_current_active_user)):
    db = await get_database()
    settings_doc = await db.settings.find_one({}, {"_id": 0})
    
    if not settings_doc:
        return {
            "bg_color": "#0b1220",
            "logo_path": None,
            "kibana_url": None
        }
    
    return settings_doc

@app.post("/api/settings")
async def update_settings(
    bg_color: Optional[str] = Form(None),
    kibana_url: Optional[str] = Form(None),
    logo: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_active_user)
):
    db = await get_database()
    settings_doc = await db.settings.find_one({}) or {}
    
    if bg_color:
        settings_doc["bg_color"] = bg_color
    
    if kibana_url is not None:
        settings_doc["kibana_url"] = kibana_url
    
    if logo:
        # Save logo file
        ext = Path(logo.filename).suffix.lower()
        if ext not in [".png", ".jpg", ".jpeg"]:
            raise HTTPException(status_code=400, detail="Only PNG/JPG allowed")
        
        filename = f"logo_{int(time.time())}{ext}"
        file_path = settings.UPLOAD_DIR / filename
        
        with open(file_path, "wb") as f:
            content = await logo.read()
            f.write(content)
        
        settings_doc["logo_path"] = str(file_path.relative_to(settings.WORK_DIR))
    
    await db.settings.replace_one({}, settings_doc, upsert=True)
    
    return {"message": "Settings updated successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
