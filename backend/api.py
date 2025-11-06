from flask import Blueprint, current_app, request
from flask_login import login_required
from . import models
import json, os, pandas as pd

bp = Blueprint("api", __name__)

@bp.get("/task/<task_id>/events")
@login_required
def task_events(task_id):
    since = request.args.get("since", type=int)
    rows = models.get_events(current_app.config["DB_PATH"], task_id, since_ts=since, limit=800)
    return {"events": [{"ts": r["ts"], "level": r["level"], "message": r["message"]} for r in rows]}

@bp.get("/task/<task_id>/meta")
@login_required
def task_meta(task_id):
    row = models.get_task(current_app.config["DB_PATH"], task_id)
    if not row:
        return {"error":"not found"}, 404
    meta = json.loads(row["meta_json"]) if row["meta_json"] else {"results":[], "severity_total":{}}
    return meta

@bp.get("/task/<task_id>/vulns")
@login_required
def task_vulns(task_id):
    row = models.get_task(current_app.config["DB_PATH"], task_id)
    if not row:
        return {"error":"not found"}, 404
    meta = json.loads(row["meta_json"]) if row["meta_json"] else {"results": []}
    all_rows = []
    base = current_app.config["WORK_DIR"]
    for r in meta.get("results", []):
        if not r.get("ok"): 
            continue
        relcsv = r.get("csv")
        if not relcsv: 
            continue
        csv_path = os.path.join(base, relcsv)
        if os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                for _, rr in df.iterrows():
                    all_rows.append({
                        "host": r.get("host"),
                        "package": str(rr.get("package","")),
                        "version": str(rr.get("version","")),
                        "fix_version": str(rr.get("fix_version","")),
                        "cve": str(rr.get("cve","")),
                        "severity": str(rr.get("severity","")),
                        "published": str(rr.get("published","")),
                    })
            except Exception:
                pass
    return {"rows": all_rows[:10000], "count": len(all_rows)}
