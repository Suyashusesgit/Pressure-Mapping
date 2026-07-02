import pyqtgraph as pg
import numpy as np
from scipy.ndimage import zoom
import config

class HeatmapVisualization(pg.GraphicsLayoutWidget):
    """
    Handles the high-resolution visualization of the 4x4 sensor matrix.
    Uses bicubic interpolation to create a smooth, professional pressure map.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Add a plot area to the widget
        self.plot = self.addPlot()
        self.plot.hideAxis('left')
        self.plot.hideAxis('bottom')
        self.plot.setMouseEnabled(x=False, y=False)
        self.plot.setAspectLocked(True)

        # Create the ImageItem that will display the heatmap
        self.image = pg.ImageItem()
        self.plot.addItem(self.image)

        # Setup custom scientific colormap (Blue -> Green -> Yellow -> Red)
        pos = np.array([stop[0] for stop in config.COLOR_STOPS])
        color = np.array([stop[1] for stop in config.COLOR_STOPS], dtype=np.ubyte)
        cmap = pg.ColorMap(pos, color)
        self.image.setColorMap(cmap)
        
        # Set the limits of the color scale
        self.image.setLevels([0, config.MAX_PRESSURE_VALUE])

        # State to store the interpolated data
        self.current_interpolated_data = None

    def update_heatmap(self, raw_data: np.ndarray):
        """
        Takes the raw 4x4 matrix, interpolates it, and updates the ImageItem.
        """
        # Bicubic interpolation (order=3) for smooth contours
        self.current_interpolated_data = zoom(raw_data, zoom=config.INTERPOLATION_FACTOR, order=3)
        
        # Prevent overshoot from interpolation bringing values below 0 or above max
        self.current_interpolated_data = np.clip(self.current_interpolated_data, 0, config.MAX_PRESSURE_VALUE)
        
        # Update the pyqtgraph image
        self.image.setImage(self.current_interpolated_data, autoLevels=False)

    def get_matrix_coords(self, mouse_x, mouse_y):
        """
        Converts a mouse click coordinate on the high-res interpolated image
        back to the 4x4 raw matrix coordinate space.
        """
        if self.current_interpolated_data is None:
            return 0, 0
            
        # Scale back by the interpolation factor
        raw_x = mouse_x / config.INTERPOLATION_FACTOR
        raw_y = mouse_y / config.INTERPOLATION_FACTOR
        return raw_x, raw_y
