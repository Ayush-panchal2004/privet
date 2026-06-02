import numpy as np
from numba import njit
from src.physics.constants import e, hbar, k_e, pi

@njit(fastmath=True)
def gamow_factor(v, Z1, Z2):
    """
    Calculates the Gamow factor for quantum tunneling probability.
    P ~ exp(-2 * pi * eta)
    eta = Z1 * Z2 * e^2 / (hbar * v) (in CGS/Gaussian)
    In SI: eta = Z1 * Z2 * e^2 / (4 * pi * epsilon_0 * hbar * v)
         = Z1 * Z2 * k_e * e^2 / (hbar * v) * (4*pi/4*pi?)
         Wait, k_e = 1/(4*pi*eps0).
         So term is Z1 * Z2 * k_e * e^2 / (hbar * v).
         Wait, Sommerfeld parameter eta = alpha * Z1 * Z2 * (c/v).
         alpha = k_e * e^2 / (hbar * c).
         So eta = k_e * e^2 / (hbar * c) * Z1 * Z2 * c/v
                = k_e * e^2 * Z1 * Z2 / (hbar * v).
    """
    if v < 1.0:
        return 0.0
        
    # Fine structure constant alpha ~ 1/137
    # eta = Z1 * Z2 * alpha * (c / v)
    # But let's use constants directly to be safe.
    
    # k_e * e^2 = 2.307e-28 J*m
    # hbar = 1.054e-34 J*s
    # factor = (k_e * e^2) / hbar = 2.18e6 m/s (approx Bohr velocity)
    
    # eta = (Z1 * Z2 * 2.18e6) / v
    
    # Using precise constants:
    # alpha * c = 2.18769e6
    
    alpha_c = 2.187691263e6
    eta = Z1 * Z2 * alpha_c / v
    
    exponent = -2 * pi * eta
    
    # Avoid underflow
    if exponent < -100:
        return 0.0
        
    return np.exp(exponent)

@njit(fastmath=True)
def sample_interaction(E_kin, Z_target, A_target):
    """
    Samples the type of interaction based on energy and target.
    Returns integer code:
    0: No interaction (Elastic scatter only via potential)
    1: Inelastic Scatter (Excitation)
    2: Capture / Fusion
    3: Spallation (if high energy)
    """
    # Simplified cross-sections
    # 1. Capture (1/v law) - dominant at low energy (thermal)
    # 2. Elastic - always present (handled by potential, but maybe hard sphere?)
    # 3. Inelastic - threshold based
    
    # Random sample
    r = np.random.random()
    
    # Thresholds (MeV in Joules)
    MeV_J = 1.602e-13
    
    if E_kin > 7.3 * MeV_J: # Spallation threshold for C12
        # High energy: Spallation probability increases
        if r < 0.1:
            return 3
            
    if E_kin > 4.4 * MeV_J: # First excited state of C12
        if r < 0.2:
            return 1
            
    # Capture probability (very low unless resonant or thermal neutron)
    # For charged particles, suppressed by Coulomb barrier (handled by Gamow)
    # If we are here, we assume we are "close" to nucleus.
    
    return 0
