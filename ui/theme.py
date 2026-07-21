import pyqtgraph as pg
from PyQt6.QtWidgets import QApplication


class Colors:

    # Surfaces (black and its subtones).
    BACKGROUND = "#121317"
    SURFACE = "#1c1e23"
    BORDER = "#2e3138"

    # Text (white and its subtones).
    TEXT_PRIMARY = "#f5f6f7"
    TEXT_SECONDARY = "#bbc1ce"
    TEXT_MUTED = "#b3b6bc"

    # Brand accent, and its hover/pressed/tint variants.
    ACCENT = "#E06939"
    ACCENT_HOVER = "#E47E55"
    ACCENT_PRESSED = "#B0532D"
    ACCENT_TINT_HOVER = "#3F2C27"
    ACCENT_TINT_PRESSED = "#57352A"

    # Plot chrome.
    PLOT_BORDER = "#565a62"
    PLOT_INSET_BACKGROUND = (46, 49, 56, 225)


STYLESHEET = f"""
QWidget#screen {{
    background-color: {Colors.BACKGROUND};
}}

QWidget#card {{
    background-color: {Colors.SURFACE};
    border: 1px solid {Colors.BORDER};
    border-radius: 18px;
}}

QWidget#panel {{
    background-color: {Colors.SURFACE};
    border: 1.5px solid {Colors.BORDER};
}}
IPlotView QLabel {{
    padding: 4px;
}}

QLabel {{
    color: {Colors.TEXT_PRIMARY};
}}

QLabel#heading {{
    color: {Colors.TEXT_PRIMARY};
    font-size: 30px;
    font-weight: 600;
}}

QLabel#subtitle {{
    color: {Colors.TEXT_SECONDARY};
    font-size: 13px;
}}

QLabel#caption {{
    color: {Colors.TEXT_MUTED};
    font-size: 11px;
}}

QLabel#metricValue {{
    color: {Colors.TEXT_PRIMARY};
    font-size: 16px;
    font-weight: 600;
}}

QPushButton {{
    background-color: {Colors.ACCENT};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    padding: 10px 0;
}}
QPushButton:hover {{
    background-color: {Colors.ACCENT_HOVER};
}}
QPushButton:pressed {{
    background-color: {Colors.ACCENT_PRESSED};
}}

QPushButton#secondaryButton {{
    background-color: {Colors.SURFACE};
    color: {Colors.ACCENT};
    border: 1.5px solid {Colors.ACCENT};
}}
QPushButton#secondaryButton:hover {{
    background-color: {Colors.ACCENT_TINT_HOVER};
}}
QPushButton#secondaryButton:pressed {{
    background-color: {Colors.ACCENT_TINT_PRESSED};
}}

QPushButton#computeButton {{
    font-size: 11px;
    padding: 4px 12px;
}}

QToolBar {{
    background-color: {Colors.SURFACE};
    border: none;
    border-bottom: 1px solid {Colors.BORDER};
    padding: 4px 8px;
    spacing: 6px;
}}
QToolButton {{
    background-color: transparent;
    color: {Colors.ACCENT};
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 500;
}}
QToolButton:hover {{
    background-color: {Colors.ACCENT_TINT_HOVER};
}}
QToolButton:pressed {{
    background-color: {Colors.ACCENT_TINT_PRESSED};
}}

QTabWidget::pane {{
    border: none;
}}
QTabBar::tab {{
    background-color: transparent;
    color: {Colors.TEXT_SECONDARY};
    padding: 8px 14px;
    margin-right: 4px;
    border-bottom: 2px solid transparent;
}}
QTabBar::tab:selected {{
    color: {Colors.ACCENT};
    border-bottom: 2px solid {Colors.ACCENT};
    font-weight: 600;
}}
QTabBar::tab:hover {{
    color: {Colors.TEXT_PRIMARY};
}}

QComboBox {{
    background-color: {Colors.SURFACE};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER};
    border-radius: 6px;
    padding: 4px 8px;
}}
QComboBox:hover {{
    border: 1px solid {Colors.ACCENT};
}}
QComboBox::drop-down {{
    border: none;
}}
QComboBox QAbstractItemView {{
    background-color: {Colors.SURFACE};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER};
    selection-background-color: {Colors.ACCENT_TINT_HOVER};
    selection-color: {Colors.ACCENT};
}}

QLineEdit {{
    background-color: {Colors.SURFACE};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER};
    border-radius: 6px;
    padding: 4px 8px;
}}
QLineEdit:hover {{
    border: 1px solid {Colors.ACCENT};
}}
QLineEdit:focus {{
    border: 1px solid {Colors.ACCENT};
}}
QLineEdit:disabled {{
    color: {Colors.TEXT_MUTED};
}}

QRadioButton {{
    color: {Colors.TEXT_PRIMARY};
    spacing: 8px;
}}
QRadioButton::indicator {{
    width: 14px;
    height: 14px;
    border-radius: 8px;
    border: 1.5px solid {Colors.BORDER};
    background-color: {Colors.SURFACE};
}}
QRadioButton::indicator:hover {{
    border: 1.5px solid {Colors.ACCENT};
}}
QRadioButton::indicator:checked {{
    border: 1.5px solid {Colors.ACCENT};
    background-color: {Colors.ACCENT};
}}

QComboBox:disabled {{
    color: {Colors.TEXT_MUTED};
}}

QSlider::groove:horizontal {{
    height: 4px;
    background: {Colors.BORDER};
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: {Colors.ACCENT};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {Colors.ACCENT};
    width: 14px;
    height: 14px;
    margin: -6px 0;
    border-radius: 7px;
}}

QProgressBar {{
    background-color: {Colors.BORDER};
    border: none;
    border-radius: 6px;
    height: 14px;
    text-align: center;
    color: {Colors.TEXT_PRIMARY};
    font-size: 11px;
}}
QProgressBar::chunk {{
    background-color: {Colors.ACCENT};
    border-radius: 6px;
}}
"""


def apply_theme(app: QApplication):
    app.setStyleSheet(STYLESHEET)

    # Give pyqtgraph plots a look consistent with the rest of the app
    # Must run before any PlotWidget is constructed since pyqtgraph reads this at creation time.
    pg.setConfigOption('background', Colors.SURFACE)
    pg.setConfigOption('foreground', Colors.TEXT_SECONDARY)
