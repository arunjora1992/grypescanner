import os, json, subprocess
from celery import Celery
import paramiko
import pandas as pd

from config.settings import Config
from . import models
from .ingest import ingest_task

SEV_KEYS = ["Critical","High","Medium","Low","Negligible","Unknown"]
SEV_ORDER = {"Critical":5,"High":4,"Medium":3,"Low":2,"Negligible":1,"Unknown":0}

celery_app = Celery(__name__, broker=Config.CELERY_BROKER_URL, backend=Config.CELERY_RESULT_BACKEND)

@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(24 * 3600, cleanup_old.s(), name="cleanup-old")

@celery_app.task
def cleanup_old():
    models.cleanup_old(Config.DB_PATH, Config.WORK_DIR, Config.RETENTION_DAYS)

def _emit(task_id, level, message):
    models.add_event(Config.DB_PATH, task_id, level, message)

@celery_app.task
def scan_task(task_id: str):
    row = models.get_task(Config.DB_PATH, task_id)
    if not row:
        return
    targets = json.loads(row["targets_json"])
    task_dir = os.path.join(Config.WORK_DIR, task_id)
    os.makedirs(task_dir, exist_ok=True)

    _emit(task_id, "INFO", f"Task {task_id} started. {len(targets)} host(s).")

    results = []
    for i, tgt in enumerate(targets, 1):
        host, user, pwd = tgt["host"], tgt["username"], tgt["password"]
        sudo_pwd = tgt.get("sudo_password") or pwd
        _emit(task_id, "INFO", f"[{i}/{len(targets)}] {host}: connecting ...")
        r = _scan_one(task_dir, host, user, pwd, sudo_pwd, task_id)
        results.append(r)

    total_counts = {k: 0 for k in SEV_KEYS}
    for r in results:
        if r.get("ok"):
            for k, v in r.get("severity", {}).items():
                total_counts[k] = total_counts.get(k, 0) + int(v or 0)

    meta = {"results": results, "severity_total": total_counts}
    models.set_task_meta(Config.DB_PATH, task_id, "finished", meta)
    _emit(task_id, "INFO", "Ingesting results into Elasticsearch...")
    try:
        count = ingest_task(task_id, Config.DB_PATH, Config.WORK_DIR, Config.ES_INDEX)
        _emit(task_id, "INFO", f"Ingested {count} documents to ES index {Config.ES_INDEX}.")
    except Exception as e:
        _emit(task_id, "ERROR", f"ES ingest failed: {e}")

    _emit(task_id, "SCAN_COMPLETE", json.dumps({"done": True}))

def _scan_one(workspace, host, username, password, sudo_password, task_id):
    client = None
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=host, username=username, password=password, timeout=25)
        _emit(task_id, "INFO", f"{host}: connected, creating tar...")

        tar_paths = Config.TAR_PATHS
        extract_dir = os.path.join(workspace, "fs")
        os.makedirs(extract_dir, exist_ok=True)

        host_ws = os.path.join(workspace, host.replace(':', '_'))
        os.makedirs(host_ws, exist_ok=True)
        local_tar = os.path.join(host_ws, f"{host}_rootfs.tar.gz")
        remote_tar = "/tmp/rootfs.tar.gz"

        # Create tar on remote system
        cmd = f"echo {sudo_password} | sudo -S tar czf {remote_tar} {tar_paths}"
        stdin, stdout, stderr = client.exec_command(cmd, get_pty=True)

        stderr_output = stderr.read().decode().strip()
        if stderr_output:
            _emit(task_id, "WARN", f"{host} (tar stderr): {stderr_output}")

        # Fetch via SFTP
        try:
            sftp = client.open_sftp()
            sftp.get(remote_tar, local_tar)
            sftp.close()
            _emit(task_id, "INFO", f"{host}: tar downloaded successfully.")
        except Exception as sftp_err:
            _emit(task_id, "ERROR", f"{host}: SFTP failed - {sftp_err}")
            return {"host": host, "ok": False, "error": f"SFTP failed - {sftp_err}"}
        finally:
            client.exec_command(f"rm -f {remote_tar}")

        # Extract locally
        extract_cmd = ["tar", "-xzf", local_tar, "-C", extract_dir]
        subprocess.run(extract_cmd, check=False)

        _emit(task_id, "INFO", f"{host}: scanning with grype...")

        json_out = os.path.join(host_ws, f"{host}_grype.json")
        cmd = ["grype", f"dir:{extract_dir}", "-o", "json"]
        with open(json_out, "w") as jf:
            proc = subprocess.Popen(cmd, stdout=jf, stderr=subprocess.PIPE, universal_newlines=True)
            while True:
                line = proc.stderr.readline()
                if not line and proc.poll() is not None:
                    break
                if line:
                    _emit(task_id, "GRYPE", f"{host}: {line.strip()}")
            ret = proc.wait()

        if ret != 0:
            _emit(task_id, "ERROR", f"{host}: grype exit {ret}")
            return {"host": host, "ok": False, "error": f"grype exit {ret}"}

        with open(json_out) as jf:
            data = json.load(jf)
        matches = data.get("matches", [])

        if not matches:
            csv_path = os.path.join(host_ws, f"{host}_results.csv")
            pd.DataFrame(columns=["sno", "package", "version", "fix_version", "cve", "severity", "published"]).to_csv(csv_path, index=False)
            return {"host": host, "ok": True, "csv": os.path.relpath(csv_path, Config.WORK_DIR), "severity": {k: 0 for k in SEV_KEYS}}

        grouped = {}
        for m in matches:
            art = (m.get("artifact", {}) or {})
            nm, ver = art.get("name"), art.get("version")
            vuln = (m.get("vulnerability", {}) or {})
            if not nm: continue
            fix_versions = vuln.get("fix", {}).get("versions", [])
            fix_version = fix_versions[0] if fix_versions else ""
            grouped.setdefault(nm, []).append({
                "name": nm,
                "version": ver,
                "cve": vuln.get("id"),
                "severity": vuln.get("severity", "Unknown"),
                "published": vuln.get("published") or "",
                "fix_version": fix_version
            })

        rows, sev_counts = [], {k: 0 for k in SEV_KEYS}
        for i, (pkg, items) in enumerate(grouped.items(), 1):
            items_sorted = sorted(items, key=lambda x: (x.get("published") or "", SEV_ORDER.get(x.get("severity"), 0)), reverse=True)
            choose = items_sorted[0]
            sev = choose["severity"] or "Unknown"
            sev_counts[sev] += 1
            rows.append({
                "sno": i,
                "package": choose["name"],
                "version": choose["version"],
                "fix_version": choose.get("fix_version", ""),
                "cve": choose["cve"],
                "severity": sev,
                "published": choose["published"]
            })

        csv_path = os.path.join(host_ws, f"{host}_results.csv")
        pd.DataFrame(rows).to_csv(csv_path, index=False)

        _emit(task_id, "INFO", f"{host}: done. {sum(sev_counts.values())} vulnerabilities found.")
        return {
            "host": host,
            "ok": True,
            "csv": os.path.relpath(csv_path, Config.WORK_DIR),
            "severity": sev_counts
        }

    except Exception as e:
        _emit(task_id, "ERROR", f"{host} exception: {e}")
        return {"host": host, "ok": False, "error": str(e)}
    finally:
        try:
            if client:
                client.close()
        except Exception:
            pass
