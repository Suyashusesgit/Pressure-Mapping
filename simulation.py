import numpy as np
import config
import logging


class PressureSimulator:
    """
    Simulates a hardware resistive sensor matrix.
    Generates a 2D numpy array representing pressure mapping data.
    """

    def __init__(self, rows=config.ROWS, cols=config.COLS):
        self.rows = rows
        self.cols = cols
        self.data = np.zeros((self.rows, self.cols), dtype=float)
        self.decay_rate = 0.90  # Pressure fades by 10% every frame

        # Precompute a grid of coordinates for Gaussian distance calculation
        y, x = np.mgrid[0:self.rows, 0:self.cols]
        self.grid_coords = np.dstack((x, y))

    def apply_pressure(
            self,
            x: float,
            y: float,
            intensity: float = 255.0,
            spread: float = 1.2):
        """
        Applies pressure to the matrix using a Gaussian distribution.

        Args:
            x (float): X-coordinate of the applied pressure (0 to cols-1).
            y (float): Y-coordinate of the applied pressure (0 to rows-1).
            intensity (float): Maximum pressure at the epicenter.
            spread (float): Standard dev of the Gaussian (how wide it spreads).
        """
        # Calculate squared Euclidean distance from the click point (x, y)
        dist_sq = (self.grid_coords[:, :, 0] - x) ** 2 + \
            (self.grid_coords[:, :, 1] - y) ** 2

        # Apply Gaussian formula: I * exp(-D^2 / (2 * spread^2))
        gaussian_splat = intensity * np.exp(-dist_sq / (2.0 * spread ** 2))

        # Add to the existing pressure data and clip to max
        self.data += gaussian_splat
        self.data = np.clip(self.data, 0, config.MAX_PRESSURE_VALUE)

    def decay(self):
        """
        Simulates the natural fading of pressure after the load is removed.
        Called on every frame update.
        """
        self.data *= self.decay_rate

        # Prevent floating point underflow issues by zeroing out very small
        # values
        self.data[self.data < 1.0] = 0.0

    def get_data(self) -> np.ndarray:
        """
        Returns the current state of the sensor matrix.
        """
        return self.data.copy()

    def clear(self):
        """
        Instantly clears all pressure from the matrix.
        """
        self.data.fill(0.0)


if __name__ == "__main__":
    # Test the module independently
    logging.basicConfig(level=logging.INFO)
    sim = PressureSimulator()

    logging.info("Initial Data:")
    print(np.round(sim.get_data(), 1))

    # Simulate a click right in the center (1.5, 1.5) of a 4x4 grid
    sim.apply_pressure(1.5, 1.5, intensity=255.0, spread=1.0)

    logging.info("After applying pressure at center (1.5, 1.5):")
    print(np.round(sim.get_data(), 1))

    # Apply decay
    sim.decay()
    logging.info("After one frame of decay:")
    print(np.round(sim.get_data(), 1))
