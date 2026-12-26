import base64
import json
import mimetypes
import os
import sys
from pathlib import Path
import webview

APP_TITLE = "Warehouse Manager 2"
CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "WarehouseManager2"
CONFIG_FILE = CONFIG_DIR / "config.json"


def resource_path(rel_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel_path


def load_config() -> dict:
    try:
        if CONFIG_FILE.exists():
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def save_config(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


class NativeApi:
    def __init__(self):
        self._window = None

    def set_window(self, window):
        self._window = window

    def get_saved_folder(self):
        cfg = load_config()
        folder = cfg.get("folder")
        if folder and Path(folder).is_dir():
            return {"path": folder, "name": Path(folder).name}
        return None

    def pick_folder(self):
        if not self._window:
            return None
        result = self._window.create_file_dialog(webview.FOLDER_DIALOG)
        if not result:
            return None
        folder = result[0] if isinstance(result, (list, tuple)) else str(result)
        if not folder or not Path(folder).is_dir():
            return None
        cfg = load_config()
        cfg["folder"] = folder
        save_config(cfg)
        return {"path": folder, "name": Path(folder).name}

    def check_folder_files(self, folder: str):
        p = Path(folder)
        if not p.is_dir():
            return {"exists": False, "has_data": False, "is_empty": True}
        entries = list(p.iterdir())
        names = {e.name for e in entries}
        return {
            "exists": True,
            "is_empty": len(entries) == 0,
            "has_data": ("depo.json" in names) or ("depo-yedek.json" in names),
        }

    def read_db(self, folder: str):
        p = Path(folder)
        main_file = p / "depo.json"
        backup_file = p / "depo-yedek.json"
        if not main_file.exists():
            if backup_file.exists():
                return {"error": "MISSING_BACKUP"}
            return {"data": None}
        text = main_file.read_text(encoding="utf-8")
        parsed = json.loads(text)
        if isinstance(parsed, list):
            v1_backup = p / "depo-v1-backup.json"
            if not v1_backup.exists():
                v1_backup.write_text(text, encoding="utf-8")
        return {"data": parsed}

    def write_db(self, folder: str, data_json: str, prev_json: str, day_key: str):
        p = Path(folder)
        p.mkdir(parents=True, exist_ok=True)
        if prev_json:
            (p / "depo-yedek.json").write_text(prev_json, encoding="utf-8")
        tmp_file = p / "depo.json.tmp"
        tmp_file.write_text(data_json, encoding="utf-8")
        os.replace(tmp_file, p / "depo.json")

        if day_key:
            bdir = p / "backups"
            bdir.mkdir(parents=True, exist_ok=True)
            daily_file = bdir / f"depo-{day_key}.json"
            if not daily_file.exists():
                daily_file.write_text(data_json, encoding="utf-8")
        return {"ok": True}

    def list_backups(self, folder: str):
        bdir = Path(folder) / "backups"
        if not bdir.is_dir():
            return []
        files = sorted(
            [f.name for f in bdir.iterdir() if f.is_file() and f.suffix.lower() == ".json"],
            reverse=True,
        )
        return files[:14]

    def save_photo(self, folder: str, filename: str, data_url: str):
        photos_dir = Path(folder) / "fotograflar"
        photos_dir.mkdir(parents=True, exist_ok=True)
        if "," not in data_url:
            return {"ok": False}
        _, b64 = data_url.split(",", 1)
        (photos_dir / filename).write_bytes(base64.b64decode(b64))
        return {"ok": True, "filename": filename}

    def load_photo(self, folder: str, filename: str):
        path = Path(folder) / "fotograflar" / filename
        if not path.is_file():
            return ""
        mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"


def main():
    api = NativeApi()
    html_file = resource_path("warehouse.html")
    window = webview.create_window(
        APP_TITLE,
        url=html_file.as_uri(),
        width=1280,
        height=820,
        min_size=(840, 560),
        js_api=api,
    )
    api.set_window(window)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
