from .qt_compat import (
    DIALOG_BUTTONS, QCheckBox, QDialog, QDialogButtonBox, QLabel, QVBoxLayout)

TITLE = "Animation Frame Actions"
HINT = "Choose how the frame actions treat the clip edges."

SHRINK_LABEL = "Clip End: -1"
LOOP_LABEL = "Loop to start at copy/duplicate"
MOVE_LOOP_LABEL = "Loop move at clip ends"


class SettingsDialog(QDialog):

    def __init__(self, options, parent=None):
        super().__init__(parent)
        self.setWindowTitle(TITLE)

        self._shrink = QCheckBox(SHRINK_LABEL)
        self._shrink.setChecked(bool(options.get("shrink_clip", False)))
        self._loop = QCheckBox(LOOP_LABEL)
        self._loop.setChecked(bool(options.get("loop_duplicate", False)))
        self._move_loop = QCheckBox(MOVE_LOOP_LABEL)
        self._move_loop.setChecked(bool(options.get("loop_move", True)))

        buttons = QDialogButtonBox(DIALOG_BUTTONS)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(HINT))
        layout.addWidget(self._shrink)
        layout.addWidget(self._loop)
        layout.addWidget(self._move_loop)
        layout.addWidget(buttons)

    def values(self):
        return {
            "shrink_clip": self._shrink.isChecked(),
            "loop_duplicate": self._loop.isChecked(),
            "loop_move": self._move_loop.isChecked(),
        }
