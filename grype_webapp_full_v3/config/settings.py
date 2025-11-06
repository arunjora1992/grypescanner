import os

class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET","change-me")
    ADMIN_USER = os.environ.get("ADMIN_USER","admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD","changeme")

    WORK_DIR = os.path.abspath(os.environ.get("WORK_DIR","/mnt/data/grype_central_workspace"))
    os.makedirs(WORK_DIR, exist_ok=True)

    DB_PATH = os.path.join(WORK_DIR, "scanner.db")
    DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DB_PATH}")
    STATIC_DIR = os.path.join(WORK_DIR, "static")
    UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
    for d in (STATIC_DIR, UPLOAD_DIR):
        os.makedirs(d, exist_ok=True)

    TAR_PATHS = os.environ.get("TAR_PATHS", "/var/lib/rpm /etc/os-release /usr/lib/os-release /etc/redhat-release /etc/centos-release /etc/system-release")

    RETENTION_DAYS = int(os.environ.get("RETENTION_DAYS","30"))

    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL","redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND","redis://localhost:6379/1")

    ELASTICSEARCH_URL = os.environ.get("ELASTICSEARCH_URL","http://localhost:9200")
    ES_INDEX = os.environ.get("ES_INDEX","vuln_scan_results")

    KIBANA_EMBED_URL = os.environ.get("KIBANA_EMBED_URL","")
