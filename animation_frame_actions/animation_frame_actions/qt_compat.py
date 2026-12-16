try:
    from PyQt5.QtCore import (
        QCoreApplication, QEvent, QItemSelection, QItemSelectionModel,
        QMetaObject, QStandardPaths, Qt)
    from PyQt5.QtWidgets import (
        QAbstractSpinBox, QApplication, QCheckBox, QDialog, QDialogButtonBox,
        QLabel, QTableView, QVBoxLayout, QWidget)
except ImportError:
    from PyQt6.QtCore import (
        QCoreApplication, QEvent, QItemSelection, QItemSelectionModel,
        QMetaObject, QStandardPaths, Qt)
    from PyQt6.QtWidgets import (
        QAbstractSpinBox, QApplication, QCheckBox, QDialog, QDialogButtonBox,
        QLabel, QTableView, QVBoxLayout, QWidget)


def _enum(owner, scope, name):
    try:
        return getattr(getattr(owner, scope), name)
    except AttributeError:
        return getattr(owner, name)


APP_DATA_LOCATION = _enum(
    QStandardPaths, "StandardLocation", "AppDataLocation")

_META_CALL = _enum(QEvent, "Type", "MetaCall")
META_CALL = getattr(_META_CALL, "value", _META_CALL)

CLEAR_AND_SELECT = _enum(
    QItemSelectionModel, "SelectionFlag", "ClearAndSelect")

SELECT = _enum(QItemSelectionModel, "SelectionFlag", "Select")

HORIZONTAL = _enum(Qt, "Orientation", "Horizontal")

DIALOG_BUTTONS = (
    _enum(QDialogButtonBox, "StandardButton", "Ok")
    | _enum(QDialogButtonBox, "StandardButton", "Cancel"))

__all__ = [
    "APP_DATA_LOCATION",
    "CLEAR_AND_SELECT",
    "DIALOG_BUTTONS",
    "HORIZONTAL",
    "META_CALL",
    "QAbstractSpinBox",
    "QApplication",
    "QCheckBox",
    "QCoreApplication",
    "QDialog",
    "QDialogButtonBox",
    "QItemSelection",
    "QItemSelectionModel",
    "QLabel",
    "QMetaObject",
    "QStandardPaths",
    "QTableView",
    "QVBoxLayout",
    "QWidget",
    "SELECT",
]
