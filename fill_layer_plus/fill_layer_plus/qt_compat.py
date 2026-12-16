try:
    from PyQt5.QtCore import QStandardPaths
except ImportError:
    from PyQt6.QtCore import QStandardPaths


def _enum(owner, scope, name):
    try:
        return getattr(getattr(owner, scope), name)
    except AttributeError:
        return getattr(owner, name)


APP_DATA_LOCATION = _enum(
    QStandardPaths, "StandardLocation", "AppDataLocation")

__all__ = ["APP_DATA_LOCATION", "QStandardPaths"]
