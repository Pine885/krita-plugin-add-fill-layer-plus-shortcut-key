from .qt_compat import QAbstractSpinBox, QApplication, QWidget

TITLEBAR_CLASS = "KisAnimTimelineDockerTitlebar"


class _SignalGuard:

    def __init__(self):
        self.widgets = []

    def __enter__(self):
        root = QApplication.activeWindow()
        if root is not None:
            for widget in root.findChildren(QWidget):
                if widget.metaObject().className() == TITLEBAR_CLASS:
                    self.widgets.extend(
                        widget.findChildren(QAbstractSpinBox))
        blocked = []
        for widget in self.widgets:
            try:
                blocked.append((widget, widget.blockSignals(True)))
            except Exception:
                pass
        self.widgets = blocked
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        for widget, was_blocked in self.widgets:
            try:
                widget.blockSignals(was_blocked)
            except Exception:
                pass
        return False


def suspend_timeline_signals():
    return _SignalGuard()
