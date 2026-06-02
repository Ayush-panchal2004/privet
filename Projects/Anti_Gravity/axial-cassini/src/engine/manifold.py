import numpy as np
from dataclasses import dataclass
from typing import Optional

# State Indices
IDX_X, IDX_Y, IDX_Z = 0, 1, 2
IDX_PX, IDX_PY, IDX_PZ = 3, 4, 5
IDX_MASS = 6
IDX_CHARGE = 7
IDX_SPIN = 8
IDX_TIME = 9
STATE_SIZE = 10

class ParticleManifold:
    """
    Manages the state of N particles in a contiguous memory block for
    CPU cache optimization and Numba acceleration.
    
    State Vector Layout per Particle:
    [x, y, z, px, py, pz, mass, charge, spin, time_alive]
    """
    
    def __init__(self, max_particles: int = 1000):
        self.max_particles = max_particles
        self.count = 0
        # Main state array: (N, 10)
        self.states = np.zeros((max_particles, STATE_SIZE), dtype=np.float64)
        # Active mask to track living particles
        self.active = np.zeros(max_particles, dtype=bool)

    def add_particle(self, 
                     pos: np.ndarray, 
                     mom: np.ndarray, 
                     mass: float, 
                     charge: float, 
                     spin: float = 0.0) -> int:
        """
        Adds a particle to the manifold. Returns the index of the new particle.
        Raises IndexError if manifold is full.
        """
        if self.count >= self.max_particles:
            # Try to find a gap from a dead particle
            free_indices = np.where(~self.active)[0]
            if len(free_indices) == 0:
                raise IndexError("ParticleManifold is full")
            idx = free_indices[0]
        else:
            idx = self.count
            self.count += 1

        self.states[idx, IDX_X:IDX_Z+1] = pos
        self.states[idx, IDX_PX:IDX_PZ+1] = mom
        self.states[idx, IDX_MASS] = mass
        self.states[idx, IDX_CHARGE] = charge
        self.states[idx, IDX_SPIN] = spin
        self.states[idx, IDX_TIME] = 0.0
        self.active[idx] = True
        
        return idx

    def remove_particle(self, idx: int):
        """Deactivates a particle."""
        if 0 <= idx < self.max_particles:
            self.active[idx] = False
            # Optional: Zero out data for cleanliness, though not strictly necessary for performance
            self.states[idx] = 0.0

    @property
    def positions(self):
        return self.states[:, IDX_X:IDX_Z+1]

    @property
    def momenta(self):
        return self.states[:, IDX_PX:IDX_PZ+1]
        
    @property
    def masses(self):
        return self.states[:, IDX_MASS]
        
    @property
    def charges(self):
        return self.states[:, IDX_CHARGE]

    def get_active_states(self):
        """Returns a view of only the active particles."""
        return self.states[self.active]
