import sys
import logging
from PyQt6.QtWidgets import QApplication

# Local imports
import config
from simulation import PressureSimulator
from gui import MainWindow

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

def main():
    """
    Main entry point for the Real-Time Pressure Mapping System.
    Orchestrates the GUI, Simulation, and Hardware components.
    """
    logging.info("Starting Real-Time Pressure Mapping System...")
    
    # Initialize the PyQt Application
    app = QApplication(sys.argv)
    app.setApplicationName(config.WINDOW_TITLE)
    
    # Instantiate the Simulation Layer
    simulator = PressureSimulator(rows=config.ROWS, cols=config.COLS)
    logging.info(f"Simulation Layer initialized: {config.ROWS}x{config.COLS} matrix")
    
    # Instantiate the GUI
    window = MainWindow(simulator)
    window.show()
    logging.info("GUI loaded successfully.")
    
    # Start the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
