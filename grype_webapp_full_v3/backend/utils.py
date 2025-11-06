import os, json

DEFAULT_SETTINGS = {
    "bg_color": "#0b1220",
    "logo_path": "",
    "kibana_url": ""
}

def load_settings():
    from config.settings import Config
    path = os.path.join(Config.WORK_DIR, "settings.json")
    if not os.path.exists(path):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(path,"r") as f: data = json.load(f)
        return {**DEFAULT_SETTINGS, **data}
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings(data: dict):
    from config.settings import Config
    path = os.path.join(Config.WORK_DIR, "settings.json")
    with open(path,"w") as f:
        json.dump(data, f, indent=2)

def safe_join(base: str, *paths: str) -> str:
    target = os.path.normpath(os.path.join(base, *paths))
    base_abs = os.path.abspath(base)
    if not os.path.abspath(target).startswith(base_abs):
        raise ValueError("Invalid path")
    return target
