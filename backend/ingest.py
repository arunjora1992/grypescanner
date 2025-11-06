# backend/ingest.py
from elasticsearch import Elasticsearch, helpers
from config.settings import Config
from . import models
import os, json, pandas as pd, time
from datetime import datetime

def get_es():
    url = Config.ELASTICSEARCH_URL
    return Elasticsearch(url, verify_certs=False)

def sanitize_date(date_str):
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00")).isoformat()
    except Exception:
        return None

def ingest_task(task_id: str, db_path: str, work_dir: str, index: str):
    row = models.get_task(db_path, task_id)
    if not row:
        return 0

    meta = json.loads(row["meta_json"]) if row["meta_json"] else {"results": []}
    total_ingested = 0
    bulk_actions = []
    timestamp = int(time.time())

    for res in meta.get("results", []):
        if not res.get("ok"):
            continue
        
        csv_file = os.path.join(work_dir, res.get("csv", ""))
        if not os.path.exists(csv_file):
            print(f"CSV missing: {csv_file}")
            continue

        try:
            df = pd.read_csv(csv_file).fillna("")
        except Exception as e:
            print(f"Failed to read CSV {csv_file}: {e}")
            continue

        for _, row in df.iterrows():
            action = {
                "_index": index,
                "_source": {
                    "task_id": task_id,
                    "host": res.get("host"),
                    "package": row.get("package") or None,
                    "version": row.get("version") or None,
                    "fix_version": row.get("fix_version") or None,
                    "cve": row.get("cve") or None,
                    "severity": row.get("severity") or None,
                    "published": sanitize_date(row.get("published")),
                    "ingested_at": timestamp
                }
            }
            bulk_actions.append(action)

    # Ingest in chunks of 500
    es = get_es()
    chunk_size = 500
    for i in range(0, len(bulk_actions), chunk_size):
        chunk = bulk_actions[i:i + chunk_size]
        try:
            resp = helpers.bulk(es, chunk, raise_on_error=False)
        except Exception as err:
            print(f"Elasticsearch error: {err}")
            continue
        
        total_ingested += len(chunk)
        print(f"[Ingest] Batch {i//chunk_size+1}: {len(chunk)} docs ingested.")

    print(f"[Ingest] Completed: {total_ingested} docs ingested for task {task_id}")
    return total_ingested

