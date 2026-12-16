import json
import os

DEFAULTS = {
    "shrink_clip": False,
    "loop_duplicate": False,
    "loop_move": True,
}


def config_path():
    from .qt_compat import APP_DATA_LOCATION, QStandardPaths
    base = QStandardPaths.writableLocation(APP_DATA_LOCATION)
    return os.path.join(base, "animation_frame_actions", "config.json")


def load(path=None):
    options = dict(DEFAULTS)
    try:
        with open(path or config_path(), encoding="utf-8") as handle:
            stored = json.load(handle)
    except Exception:
        return options
    if not isinstance(stored, dict):
        return options
    for key, default in DEFAULTS.items():
        if isinstance(stored.get(key), bool):
            options[key] = stored[key]
        else:
            options[key] = default
    return options


def save(options, path=None):
    target = path or config_path()
    stored = {}
    for key, default in DEFAULTS.items():
        value = options.get(key, default)
        stored[key] = value if isinstance(value, bool) else default
    try:
        folder = os.path.dirname(target)
        if folder:
            os.makedirs(folder, exist_ok=True)
        temp = target + ".tmp"
        with open(temp, "w", encoding="utf-8") as handle:
            json.dump(stored, handle, indent=4, sort_keys=True)
            handle.write("\n")
        os.replace(temp, target)
    except Exception:
        pass
