from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QScrollArea, QTableWidget


def forward_wheel_to_scroll_area(widget, event) -> bool:
    delta = event.angleDelta().y()
    if not delta:
        return False
    parent = widget.parentWidget()
    while parent is not None and not isinstance(parent, QScrollArea):
        parent = parent.parentWidget()
    if parent is None:
        return False
    scrollbar = parent.verticalScrollBar()
    if scrollbar.maximum() <= 0:
        return False
    scrollbar.setValue(scrollbar.value() - int(delta * 0.6))
    event.accept()
    return True


class ScrollAreaWheelFilter(QObject):
    def eventFilter(self, watched, event) -> bool:
        if event.type() == QEvent.Type.Wheel:
            return forward_wheel_to_scroll_area(watched, event)
        return False


class PageScrollTable(QTableWidget):
    def wheelEvent(self, event) -> None:
        if forward_wheel_to_scroll_area(self, event):
            return
        super().wheelEvent(event)
