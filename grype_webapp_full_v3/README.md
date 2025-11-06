# Grype Central – v3 (ES + Kibana + Ingestion + Vuln Table)

**What's new**
- Elasticsearch + Kibana in docker-compose
- Auto-ingestion of CSV results to ES index `vuln_scan_results`
- Analytics page embeds Kibana
- Task page shows full **Vulnerabilities table** (host, severity, package, version, fix version, CVE, published)
- Alignment fixes (fixed table widths, wrappers, responsive)

## Run
```bash
docker compose build --no-cache
docker compose up -d
# UI: http://<host>:5000 (admin/changeme)
# Kibana: http://<host>:5601
```
