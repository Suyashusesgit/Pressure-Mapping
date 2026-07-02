import numpy as np
from collections import deque
import config

class SignalProcessor:
    """
    Handles digital signal processing (DSP) for the incoming 4x4 matrix data.
    Provides Moving Average filtering, Baseline Calibration, and Thresholding.
    """
    def __init__(self, rows=config.ROWS, cols=config.COLS):
        self.rows = rows
        self.cols = cols
        
        # Buffer for Moving Average Filter
        self.window_size = config.MOVING_AVERAGE_WINDOW
        self.history = deque(maxlen=self.window_size)
        
        # Baseline (tare) matrix
        self.baseline = np.zeros((self.rows, self.cols), dtype=float)
        
        # Calibration state
        self.is_calibrating = False
        self.calibration_buffer = []
        self.calibration_frames_required = 30  # Average over 30 frames (0.5s at 60FPS)

    def process(self, raw_data: np.ndarray) -> np.ndarray:
        """
        Applies the full DSP pipeline to the raw frame.
        Pipeline: 1. Calibration -> 2. Baseline Subtraction -> 3. Moving Average -> 4. Threshold
        """
        # 1. Handle Calibration Logic
        if self.is_calibrating:
            self.calibration_buffer.append(raw_data.copy())
            if len(self.calibration_buffer) >= self.calibration_frames_required:
                self._finish_calibration()
            
            # During calibration, just return zeros so the screen is blank
            return np.zeros_like(raw_data)

        # 2. Baseline Subtraction (Tare)
        # Subtract ambient noise/baseline and prevent negative values
        calibrated_data = raw_data - self.baseline
        calibrated_data = np.clip(calibrated_data, 0, config.MAX_PRESSURE_VALUE)

        # 3. Moving Average Filter (Temporal Smoothing)
        self.history.append(calibrated_data)
        smoothed_data = np.mean(self.history, axis=0)

        # 4. Noise Thresholding
        # Ignore random noise below a tiny threshold (e.g. 5.0)
        smoothed_data[smoothed_data < 5.0] = 0.0

        return smoothed_data

    def start_calibration(self):
        """ Begins the baseline calibration process """
        self.is_calibrating = True
        self.calibration_buffer.clear()
        
    def _finish_calibration(self):
        """ Calculates the new baseline from the buffer """
        self.baseline = np.mean(self.calibration_buffer, axis=0)
        self.is_calibrating = False
        self.calibration_buffer.clear()
        print("Calibration complete. New baseline established.")
