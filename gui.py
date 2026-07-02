import time
import numpy as np
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QFrame
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont

import config
from heatmap import HeatmapVisualization
from simulation import PressureSimulator
from filters import SignalProcessor
from utils import CSVLogger
from serial_manager import SerialManager

class MainWindow(QMainWindow):
    def __init__(self, simulator: PressureSimulator):
        super().__init__()
        self.simulator = simulator
        self.processor = SignalProcessor()
        self.logger = CSVLogger()
        self.hardware = SerialManager()
        
        self.setWindowTitle(config.WINDOW_TITLE)
        self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        # Style the window with a professional dark theme
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e2e; }
            QLabel { color: #cdd6f4; font-family: 'Segoe UI', Arial, sans-serif; }
            QPushButton { 
                background-color: #89b4fa; color: #11111b; 
                border-radius: 4px; padding: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: #74c7ec; }
            QPushButton:disabled { background-color: #45475a; color: #a6adc8; }
            QFrame#panel { background-color: #181825; border-radius: 8px; }
        """)

        # Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # 1. Heatmap Widget (Left Side)
        self.heatmap = HeatmapVisualization()
        main_layout.addWidget(self.heatmap, stretch=3)

        # 2. Control Panel (Right Side)
        control_panel = QFrame()
        control_panel.setObjectName("panel")
        panel_layout = QVBoxLayout(control_panel)
        main_layout.addWidget(control_panel, stretch=1)

        # Title Label
        title_lbl = QLabel("SYSTEM METRICS")
        title_lbl.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(title_lbl)

        # Stats Labels
        self.lbl_max_pressure = QLabel("Max Pressure: 0.0")
        self.lbl_avg_pressure = QLabel("Avg Pressure: 0.0")
        self.lbl_fps = QLabel("FPS: 0")
        self.lbl_status = QLabel("Status: Simulation Mode")
        
        for lbl in [self.lbl_max_pressure, self.lbl_avg_pressure, self.lbl_fps, self.lbl_status]:
            lbl.setFont(QFont("Arial", 12))
            panel_layout.addWidget(lbl)
            
        panel_layout.addStretch()

        # Buttons
        self.btn_calibrate = QPushButton("Calibrate Baseline")
        self.btn_calibrate.clicked.connect(self.processor.start_calibration)
        panel_layout.addWidget(self.btn_calibrate)

        self.btn_clear = QPushButton("Clear Map")
        self.btn_clear.clicked.connect(self.simulator.clear)
        panel_layout.addWidget(self.btn_clear)

        self.btn_save = QPushButton("Start CSV Logging")
        self.btn_save.clicked.connect(self.toggle_logging)
        panel_layout.addWidget(self.btn_save)

        self.btn_connect = QPushButton("Connect Serial Hardware")
        self.btn_connect.clicked.connect(self.toggle_hardware)
        panel_layout.addWidget(self.btn_connect)

        # FPS Calculation Variables
        self.last_time = time.time()
        self.frame_count = 0
        self.is_mouse_down = False
        
        # Connect mouse events
        self.heatmap.image.mousePressEvent = self.on_mouse_press
        self.heatmap.image.mouseMoveEvent = self.on_mouse_move
        self.heatmap.image.mouseReleaseEvent = self.on_mouse_release

        # Main Update Timer (60 FPS)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(1000 // config.FPS_TARGET)

    def toggle_hardware(self):
        if self.hardware.is_connected:
            self.hardware.disconnect()
            self.btn_connect.setText("Connect Serial Hardware")
            self.btn_connect.setStyleSheet("background-color: #89b4fa; color: #11111b;")
        else:
            success = self.hardware.connect()
            if success:
                self.btn_connect.setText("Disconnect Hardware")
                self.btn_connect.setStyleSheet("background-color: #a6e3a1; color: #11111b;") # Green
            else:
                self.lbl_status.setText("Status: Connection Failed")

    def toggle_logging(self):
        if self.logger.is_logging:
            self.logger.stop_logging()
            self.btn_save.setText("Start CSV Logging")
            self.btn_save.setStyleSheet("background-color: #89b4fa; color: #11111b;")
        else:
            self.logger.start_logging()
            self.btn_save.setText("Stop CSV Logging")
            self.btn_save.setStyleSheet("background-color: #f38ba8; color: #11111b;") # Red when recording

    def on_mouse_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.hardware.is_connected:
            self.is_mouse_down = True
            self.apply_mouse_pressure(event.pos())
        elif event.button() == Qt.MouseButton.RightButton:
            self.simulator.clear()
        event.accept()

    def on_mouse_move(self, event):
        if self.is_mouse_down and not self.hardware.is_connected:
            self.apply_mouse_pressure(event.pos())
        event.accept()

    def on_mouse_release(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_mouse_down = False
        event.accept()

    def apply_mouse_pressure(self, pos):
        x_raw, y_raw = self.heatmap.get_matrix_coords(pos.x(), pos.y())
        self.simulator.apply_pressure(x_raw, y_raw, intensity=255.0, spread=1.2)

    def update_frame(self):
        # 1. Fetch raw data from Hardware or Simulation
        if self.hardware.is_connected:
            hw_data = self.hardware.read_frame()
            if hw_data is not None:
                raw_data = hw_data
            else:
                # If there's no new hardware data this frame, skip update
                return
        else:
            self.simulator.decay()
            raw_data = self.simulator.get_data()
        
        # 2. Digital Signal Processing
        processed_data = self.processor.process(raw_data)
        
        # 3. Log Data (if enabled)
        if self.logger.is_logging:
            self.logger.log_frame(processed_data)
        
        # 4. Update UI
        self.heatmap.update_heatmap(processed_data)
        
        max_p = np.max(processed_data)
        avg_p = np.mean(processed_data)
        self.lbl_max_pressure.setText(f"Max Pressure: {max_p:.1f}")
        self.lbl_avg_pressure.setText(f"Avg Pressure: {avg_p:.1f}")
        
        if self.processor.is_calibrating:
            self.lbl_status.setText("Status: CALIBRATING...")
            self.lbl_status.setStyleSheet("color: #f38ba8; font-weight: bold;")
        elif self.hardware.is_connected:
            self.lbl_status.setText(f"Status: HARDWARE MODE ({self.hardware.port})")
            self.lbl_status.setStyleSheet("color: #a6e3a1;")
        else:
            self.lbl_status.setText("Status: Simulation Mode")
            self.lbl_status.setStyleSheet("color: #cdd6f4;")
        
        # 5. FPS Logic
        self.frame_count += 1
        now = time.time()
        if now - self.last_time >= 1.0:
            self.lbl_fps.setText(f"FPS: {self.frame_count}")
            self.frame_count = 0
            self.last_time = now
