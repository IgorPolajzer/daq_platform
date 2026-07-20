from PyQt6.QtWidgets import QApplication


class Colors:

    # Surfaces
    BACKGROUND = "#f4f5f7"
    SURFACE = "#ffffff"
    BORDER = "#e2e4e9"

    # Text
    TEXT_PRIMARY = "#1c1e21"
    TEXT_SECONDARY = "#8a8f98"
    TEXT_MUTED = "#a3a8b3"

    # Brand accent, and its hover/pressed/tint variants.
    ACCENT = "#E06939"
    ACCENT_HOVER = "#E47E55"
    ACCENT_PRESSED = "#B0532D"
    ACCENT_TINT_HOVER = "#FCF0EB"
    ACCENT_TINT_PRESSED = "#F9E1D7"

    # Plot chrome (also used directly by pyqtgraph pens, which QSS can't reach).
    PLOT_BORDER = "#555555"


# Object names widgets can opt into to pick up a shared look, applied once at
# the QApplication level (see apply_theme) so every window shares one style.
STYLESHEET = f"""
QWidget#screen {{
    background-color: {Colors.BACKGROUND};
}}

QWidget#card {{
    background-color: {Colors.SURFACE};
    border: 1px solid {Colors.BORDER};
    border-radius: 18px;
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

QPushButton {{
    background-color: {Colors.ACCENT};
    color: {Colors.SURFACE};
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

IPlotView {{
    border: 2.5px solid {Colors.PLOT_BORDER};
}}
IPlotView QLabel {{
    padding: 4px;
}}
"""


def apply_theme(app: QApplication):
    app.setStyleSheet(STYLESHEET)
