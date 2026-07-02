"""
Configuration Module for the Real-Time Pressure Mapping System.

This module defines the global constants used across the application.
Having a central configuration makes it easy to transition from the
mouse simulation to hardware, or to update the sensor matrix size
when moving to OECT-based pressure sensors.
"""

# Hardware / Matrix Settings
ROWS = 32
COLS = 32
SENSOR_COUNT = ROWS * COLS

# Visualization / GUI Settings
FPS_TARGET = 60
INTERPOLATION_FACTOR = 10  # Scales the 4x4 matrix up by a factor of 10x for rendering

# Colormap defining Blue -> Green -> Yellow -> Red
# PyQtGraph expects RGB or RGBA tuples for Custom Colormaps.
# Format: (R, G, B, A)
COLOR_STOPS = [
    (0.0, (0, 0, 255, 255)),     # Blue (Lowest Pressure)
    (0.33, (0, 255, 0, 255)),    # Green
    (0.66, (255, 255, 0, 255)),  # Yellow
    (1.0, (255, 0, 0, 255))      # Red (Highest Pressure)
]

# Signal Processing Defaults
MOVING_AVERAGE_WINDOW = 5
MAX_PRESSURE_VALUE = 255.0  # Assuming 8-bit ADC output for simulated/hardware values

# GUI Window Settings
WINDOW_TITLE = "Real-Time Pressure Mapping System"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# Serial Communication (For Future Hardware Phase)
DEFAULT_BAUD_RATE = 115200
DEFAULT_PORT = "COM3"  # Windows standard, adjust for Mac/Linux as needed
