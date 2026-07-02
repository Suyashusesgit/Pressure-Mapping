import os
import csv
import time
from datetime import datetime
import numpy as np

class CSVLogger:
    """
    Handles logging of real-time sensor data to a CSV file.
    """
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.is_logging = False
        self.current_file = None
        self.csv_writer = None
        
        # Ensure data directory exists
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def start_logging(self):
        """ Creates a new CSV file and writes the header """
        if self.is_logging:
            return
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"session_{timestamp}.csv"
        filepath = os.path.join(self.data_dir, filename)
        
        self.current_file = open(filepath, mode='w', newline='')
        self.csv_writer = csv.writer(self.current_file)
        
        # Build header: Timestamp, MaxPressure, AvgPressure, S1, S2, ..., S16
        header = ["Timestamp", "MaxPressure", "AvgPressure"]
        for i in range(16):
            header.append(f"S{i+1}")
            
        self.csv_writer.writerow(header)
        self.is_logging = True
        print(f"Started logging to {filepath}")
        
    def stop_logging(self):
        """ Closes the CSV file """
        if not self.is_logging:
            return
            
        self.current_file.close()
        self.is_logging = False
        self.current_file = None
        self.csv_writer = None
        print("Stopped logging.")

    def log_frame(self, data: np.ndarray):
        """ Logs a single frame of data if logging is active """
        if not self.is_logging:
            return
            
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        max_p = round(float(np.max(data)), 2)
        avg_p = round(float(np.mean(data)), 2)
        
        # Flatten the 4x4 matrix into a 1D array of 16 values
        flattened = np.round(data.flatten(), 2).tolist()
        
        row = [timestamp, max_p, avg_p] + flattened
        self.csv_writer.writerow(row)
