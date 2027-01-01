"""
Capture FASLR windows and dialogs for the documentation.

Qt's offscreen platform has no desktop window manager to draw title bars
or borders. These helpers draw them using the widget's palette and return
a pixmap for ``render.py`` to save. ``DarkFusion`` supplies the palette for
dark screenshots.
"""

from PyQt6.QtCore import (
    QPoint,
    QRect,
    QSize,
    Qt,
)
from PyQt6.QtGui import (
    QColor,
    QPainter,
    QPalette,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QApplication,
    QProxyStyle,
    QWidget,
)


class DarkFusion(QProxyStyle):
    """
    Use Qt's Fusion style with a dark palette for offscreen rendering.

    FASLR requests the active style's standard palette when it applies a
    color scheme. Overriding ``standardPalette()`` keeps that operation from
    restoring Fusion's default colors during a dark screenshot run.
    """

    def standardPalette(self) -> QPalette:
        """
        Build the application palette for dark screenshots.

        Returns
        -------
        QPalette
            A gray palette with distinct backgrounds for alternating table rows and blue
            highlights, accents and links.
        """
        palette = QPalette(QColor("#353535"))
        role = QPalette.ColorRole
        palette.setColor(role.Base, QColor("#242424"))
        palette.setColor(role.AlternateBase, QColor("#303030"))
        palette.setColor(role.Highlight, QColor("#246da8"))
        palette.setColor(role.Accent, QColor("#4299dc"))
        palette.setColor(role.Link, QColor("#78bfff"))
        return palette


def framed(widget: QWidget, *, dialog: bool = False) -> QPixmap:
    """
    Capture a widget and draw a desktop frame around its contents.

    ``widget.grab()`` captures the widget and its children. The frame adds
    a border, title bar and window controls. Long titles are shortened
    with an ellipsis so they stay centered without overlapping the controls.

    Parameters
    ----------
    widget : QWidget
        The main window or dialog to capture.
    dialog : bool, optional
        If true, draw only the close button. Otherwise, also draw the minimize and
        maximize buttons.

    Returns
    -------
    QPixmap
        The framed pixmap at the original capture's device pixel ratio.
    """
    # Capture the widget and its children without desktop decorations.
    content = widget.grab()

    # The resulting QPixmap only captures the window's interior, so we need to add it back along with the title bar.
    # Make room for the title bar and a one-pixel border on each side.
    width = widget.width() + 2
    bar = 38
    # Preserve the original pixel density so Qt can paint in logical coordinates.
    scale = content.devicePixelRatio()
    frame = QPixmap(QSize(width, widget.height() + bar + 1) * scale)
    frame.setDevicePixelRatio(scale)

    # Fill the frame with the border color and place the capture below the title bar.
    palette = widget.palette()
    frame.fill(palette.mid().color())
    with QPainter(frame) as painter:
        painter.fillRect(1, 1, width - 2, bar - 2, palette.window())
        painter.drawPixmap(1, bar, content)

        # Reserve equal margins so the title stays centered and clears the controls.
        painter.setPen(palette.windowText().color())
        font = widget.font()
        font.setBold(True)
        painter.setFont(font)
        controls = 44 if dialog else 110
        title = QRect(controls, 0, width - 2 * controls, bar)
        text = painter.fontMetrics().elidedText(
            widget.windowTitle(), Qt.TextElideMode.ElideRight, title.width()
        )
        painter.drawText(title, Qt.AlignmentFlag.AlignCenter, text)

        # Draw the controls relative to the center of the close button.
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(width - 21, bar // 2)
        # Only the main window has minimize and maximize buttons.
        if not dialog:
            painter.drawLine(-71, 4, -61, 4)
            painter.drawRect(-37, -4, 8, 8)

        # Draw the circular close button and its X on both windows and dialogs.
        painter.setBrush(palette.midlight())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(-12, -12, 24, 24)
        painter.setPen(palette.windowText().color())
        painter.drawLine(-4, -4, 4, 4)
        painter.drawLine(-4, 4, 4, -4)
    return frame


def capture(
    window: QWidget,
    dialog: QWidget | None = None,
    size: tuple[int, int] | None = None,
    *,
    alongside: QWidget | None = None,
) -> QPixmap:
    """
    Capture the main window alone or with one or two dialogs in front.

    Show the foreground widget, process pending Qt events and clear its
    focus before capturing it. When a dialog is supplied, dim the main
    window and center the framed dialog or pair of dialogs over it.

    Parameters
    ----------
    window : QWidget
        The main window supplied to the screenshot scene.
    dialog : QWidget | None, optional
        Optional foreground dialog to display over the window.
    size : tuple[int, int] | None, optional
        Optional ``(width, height)`` in logical pixels. This resizes the dialog if
        supplied, otherwise the main window.
    alongside : QWidget | None, optional
        A second widget to place 24 logical pixels to the left of the foreground dialog.
        Ignored when ``dialog`` is omitted.

    Returns
    -------
    QPixmap
        A single pixmap containing the entire framed workspace.

    Raises
    ------
    ValueError
        If either framed dialog extends outside the window.
    """
    widget = dialog or window
    if size:
        widget.resize(*size)
    widget.show()
    QApplication.processEvents()
    widget.clearFocus()
    QApplication.processEvents()
    frame = framed(window)
    if dialog is None:
        return frame
    dialogs = (alongside, dialog) if alongside is not None else (dialog,)
    fronts = [framed(widget, dialog=True) for widget in dialogs]
    canvas = QRect(QPoint(), frame.deviceIndependentSize().toSize())
    gap = 24
    width = sum(front.deviceIndependentSize().width() for front in fronts)
    left = round((canvas.width() - width - gap * (len(fronts) - 1)) / 2)
    with QPainter(frame) as painter:
        painter.fillRect(canvas, QColor(0, 0, 0, 55))
        for front in fronts:
            bounds = QRect(QPoint(), front.deviceIndependentSize().toSize())
            bounds.moveCenter(canvas.center())
            if alongside is not None:
                bounds.moveLeft(left)
            if not canvas.contains(bounds):
                raise ValueError(
                    f"Dialog too large for capture: {dialog.windowTitle()}"
                )
            for radius in range(1, 17):
                painter.fillRect(
                    bounds.adjusted(-radius, 4 - radius, radius, 4 + radius),
                    QColor(0, 0, 0, 6),
                )
            painter.drawPixmap(bounds.topLeft(), front)
            left += bounds.width() + gap
    return frame
