import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QStyle, QStyleOption
from PyQt6.QtGui import QPainter

from core.RingBuffer import RingBuffer


class IPlotView(QWidget):

    def __init__(self, buffer: RingBuffer, sample_rate: float,
                 title: str, x_label: str, y_label: str, parent=None):
        super().__init__(parent)
        self._buffer = buffer
        self._sample_rate = sample_rate
        self.setObjectName("panel")

        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setLabel('top', title)
        self._plot_widget.setLabel('bottom', x_label)
        self._plot_widget.setLabel('left', y_label)
        self._plot_widget.setMouseEnabled(x=False, y=False)

        self._info_row = QHBoxLayout()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot_widget)
        layout.addLayout(self._info_row)

    def update_plot(self):
        raise NotImplementedError

    def set_y_range(self, amplitude: float):
        self._plot_widget.setYRange(-amplitude, amplitude)

    def paintEvent(self, event):
        option = QStyleOption()
        option.initFrom(self)
        painter = QPainter(self)
        self.style().drawPrimitive(QStyle.PrimitiveElement.PE_Widget, option, painter, self)
