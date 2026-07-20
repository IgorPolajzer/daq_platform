import numpy as np
import pyqtgraph as pg
from PyQt6.QtCore import QRectF

from data_types.WindowFunction import WindowFunction
from ui.components.plots.constants import INSET_WINDOW_WIDTH, INSET_WINDOW_HEIGHT, INSET_WINDOW_MARGIN, INSET_WINDOW_SAMPLES
from ui.theme import Colors


class WindowInset:

    def __init__(self, plot_widget: pg.PlotWidget):
        self._plot_widget = plot_widget

        self._view_box = pg.ViewBox(border=pg.mkPen(Colors.PLOT_BORDER), enableMouse=False, enableMenu=False)
        self._view_box.setBackgroundColor(Colors.PLOT_INSET_BACKGROUND)
        self._view_box.setRange(xRange=(0, 1), yRange=(-0.05, 1.1), padding=0)
        self._view_box.setZValue(10)
        plot_widget.scene().addItem(self._view_box)

        self._curve = pg.PlotDataItem(pen='y')
        self._view_box.addItem(self._curve)

        # Keep the inset anchored to the corner when the plot resizes.
        plot_widget.getPlotItem().vb.sigResized.connect(self._position)
        self._position()


    def set_window(self, window: WindowFunction):
        window_signal = window.determine_window()(INSET_WINDOW_SAMPLES)
        time_axis = np.linspace(0, 1, INSET_WINDOW_SAMPLES)
        self._curve.setData(time_axis, window_signal)

    def _position(self):
        plot_rect = self._plot_widget.getPlotItem().vb.sceneBoundingRect()

        x = plot_rect.right() - INSET_WINDOW_WIDTH - INSET_WINDOW_MARGIN
        y = plot_rect.top() + INSET_WINDOW_MARGIN
        w = INSET_WINDOW_WIDTH
        h = INSET_WINDOW_HEIGHT

        self._view_box.setGeometry(QRectF(x, y, w, h))
