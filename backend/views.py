import json, time, os
from flask import Blueprint, render_template, request, redirect, url_for, send_file, abort, current_app, flash
from flask_login import login_required, current_user
from . import models
from .utils import safe_join, load_settings, save_settings

bp = Blueprint("views", __name__)

@bp.before_app_request
def _housekeep():
    models.cleanup_old(current_app.config["DB_PATH"], current_app.config["WORK_DIR"], current_app.config["RETENTION_DAYS"])

@bp.route("/")
@login_required
def dashboard():
    rows = models.list_tasks(current_app.config["DB_PATH"], limit=100)
    tasks = []
    for r in rows:
        tasks.append({
            "id": r["id"],
            "created_at_h": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(r["created_at"])),
            "status": r["status"],
            "target_count": len(json.loads(r["targets_json"]))
        })
    return render_template("dashboard.html", tasks=tasks, settings=load_settings())

@bp.route("/new")
@login_required
def new_task():
    return render_template("new.html", ts=int(time.time()), settings=load_settings())

def parse_targets(text: str):
    text = (text or "").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
        out = []
        for item in data:
            out.append({
                "host": item.get("host"),
                "username": item.get("username"),
                "password": item.get("password"),
                "sudo_password": item.get("sudo_password") or item.get("password"),
            })
        return [x for x in out if x["host"] and x["username"] and x["password"]]
    except Exception:
        pass
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            parts = [p for p in line.split() if p]
        if len(parts) >= 3:
            host, user, pwd = parts[:3]
            sudo_pwd = parts[3] if len(parts) >= 4 else pwd
            out.append({"host":host, "username":user, "password":pwd, "sudo_password":sudo_pwd})
    return out

@bp.post("/start")
@login_required
def start_task():
    prefix = request.form.get("prefix") or f"scan_{int(time.time())}"
    targets_raw = request.form.get("targets")
    targets = parse_targets(targets_raw)
    if not targets:
        flash("Provide at least one valid target")
        return redirect(url_for("views.new_task"))
    task_id = str(int(time.time()*1000))
    models.insert_task(current_app.config["DB_PATH"], {
        "id": task_id,
        "created_at": int(time.time()),
        "created_by": current_user.id,
        "prefix": prefix,
        "targets_json": json.dumps(targets),
        "status": "queued"
    })
    from .worker import scan_task
    scan_task.delay(task_id)
    return redirect(url_for("views.task_detail", task_id=task_id))

@bp.route("/task/<task_id>")
@login_required
def task_detail(task_id):
    row = models.get_task(current_app.config["DB_PATH"], task_id)
    if not row: abort(404)
    meta = json.loads(row["meta_json"]) if row["meta_json"] else {"results":[], "severity_total":{}}
    task = dict(row)
    task["created_at_h"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(row["created_at"]))
    return render_template("task.html", task=task, meta=meta, settings=load_settings())

@bp.route("/download/any/<path:relpath>")
@login_required
def download_any(relpath):
    safe = safe_join(current_app.config["WORK_DIR"], relpath)
    if not os.path.exists(safe): abort(404)
    return send_file(safe, as_attachment=True)

@bp.route("/settings", methods=["GET","POST"])
@login_required
def settings():
    st = load_settings()
    if request.method == "POST":
        bg = request.form.get("bg_color") or st["bg_color"]
        st["bg_color"] = bg
        kib = request.form.get("kibana_url","").strip()
        st["kibana_url"] = kib
        f = request.files.get("logo")
        if f and f.filename:
            ext = os.path.splitext(f.filename)[1].lower()
            if ext not in (".png",".jpg",".jpeg"):
                flash("Only PNG/JPG allowed")
            else:
                data = f.read()
                fname = f"logo_{int(time.time())}{ext}"
                out = os.path.join(current_app.config["UPLOAD_DIR"], fname)
                with open(out,"wb") as wf: wf.write(data)
                rel = os.path.relpath(out, os.path.join(current_app.config["WORK_DIR"], "static"))
                st["logo_path"] = rel
        save_settings(st)
        flash("Saved!")
        return redirect(url_for("views.settings"))
    return render_template("settings.html", settings=load_settings())

# ---- user management (admin only) ----
@bp.route("/users", methods=["GET","POST"])
@login_required
def users():
    urow = models.get_user(current_app.config["DB_PATH"], current_user.id)
    if not urow or urow["role"] != "admin":
        abort(403)
    if request.method == "POST":
        newu = request.form.get("username","").strip()
        pwd = request.form.get("password","")
        role = request.form.get("role","user")
        if not newu or not pwd:
            flash("Username and password required")
        else:
            try:
                models.create_user(current_app.config["DB_PATH"], newu, pwd, role)
                flash("User created")
            except Exception as e:
                flash(f"Error: {e}")
        return redirect(url_for("views.users"))
    rows = models.list_users(current_app.config["DB_PATH"])
    users = [{"username": r["username"], "role": r["role"], "created_at_h": time.strftime("%Y-%m-%d %H:%M", time.gmtime(r["created_at"]))} for r in rows]
    return render_template("users.html", users=users, settings=load_settings())

@bp.post("/users/delete")
@login_required
def users_delete():
    urow = models.get_user(current_app.config["DB_PATH"], current_user.id)
    if not urow or urow["role"] != "admin":
        abort(403)
    target = request.form.get("username","")
    if target and target != current_user.id:  # prevent self-delete
        models.delete_user(current_app.config["DB_PATH"], target)
    return redirect(url_for("views.users"))

@bp.get("/analytics")
@login_required
def analytics():
    st = load_settings()
    kib = st.get("kibana_url") or ""
    return render_template("analytics.html", settings=st, kibana_url=kib)
