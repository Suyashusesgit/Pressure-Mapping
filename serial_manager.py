import serial
import serial.tools.list_ports
import numpy as np
import time
import logging

import config

class SerialManager:
    """
    Manages the connection to the hardware (Arduino/ESP32).
    Reads the comma-separated string of 16 values and reshapes it to a 4x4 matrix.
    """
    def __init__(self, port=None, baudrate=config.DEFAULT_BAUD_RATE):
        self.port = port
        self.baudrate = baudrate
        self.connection = None
        self.is_connected = False

    def connect(self) -> bool:
        """ Attempts to open the serial port. """
        if self.port is None:
            # Auto-detect the first available port if none is provided
            available_ports = list(serial.tools.list_ports.comports())
            if not available_ports:
                logging.error("No serial ports found.")
                return False
            self.port = available_ports[0].device
            logging.info(f"Auto-selected port: {self.port}")

        try:
            self.connection = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2) # Give microcontroller time to reset
            self.is_connected = True
            logging.info(f"Connected to hardware on {self.port} at {self.baudrate} baud.")
            return True
        except serial.SerialException as e:
            logging.error(f"Failed to connect to {self.port}: {e}")
            self.connection = None
            self.is_connected = False
            return False

    def disconnect(self):
        """ Closes the serial port. """
        if self.connection and self.connection.is_open:
            self.connection.close()
        self.is_connected = False
        logging.info("Hardware disconnected.")

    def read_frame(self) -> np.ndarray:
        """
        Reads a line of serial data, expects "v1,v2,...,v16\n",
        and returns a 4x4 numpy matrix.
        Returns None if there was a read error or malformed data.
        """
        if not self.is_connected:
            return None

        try:
            if self.connection.in_waiting > 0:
                line = self.connection.readline().decode('utf-8').strip()
                
                # Split the comma-separated string
                values = line.split(',')
                if len(values) == config.SENSOR_COUNT:
                    # Convert to floats and reshape to 4x4
                    matrix = np.array([float(v) for v in values]).reshape((config.ROWS, config.COLS))
                    return matrix
                else:
                    logging.warning(f"Malformed serial data. Expected {config.SENSOR_COUNT} values, got {len(values)}")
                    return None
        except Exception as e:
            logging.error(f"Error reading from serial: {e}")
            return None
        
        return None
