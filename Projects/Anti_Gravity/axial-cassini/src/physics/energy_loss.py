import numpy as np
from numba import njit
from src.physics.constants import c, m_e, e, epsilon_0, pi, Z_C12, A_C12

# Constants for Bethe-Bloch
K = 4 * pi * e**4 / (m_e * c**2 * (4 * pi * epsilon_0)**2) # [J m^2] roughly
# K in MeV cm^2 / mol is 0.307075. We need SI or consistent units.
# Let's stick to SI for calculation then convert if needed.
# K_SI = 4 * pi * (1.6e-19)^4 / (9.1e-31 * 3e8^2 * (1.1e-10)^2) ...
# Actually, let's use the pre-calculated factor from literature or derive carefully.
# K = 0.307 MeV cm^2 / g * A / Z_A (if using density)
# Here we calculate dE/dx in J/m.

MEAN_EXCITATION_POTENTIAL_C = 78 * 1.602e-19 # Carbon I ~ 78 eV in Joules

@njit(fastmath=True)
def bethe_bloch(beta, gamma, z_particle, Z_target, A_target, I_target):
    """
    Calculates -dE/dx (Stopping Power) using the Bethe-Bloch formula.
    Returns Energy loss per meter [J/m].
    
    beta: v/c of particle
    gamma: Lorentz factor
    z_particle: Charge number of incident particle (e.g., 1 for proton)
    Z_target: Atomic number of target
    A_target: Atomic mass number of target
    I_target: Mean excitation potential [J]
    """
    if beta <= 0.01: # Low velocity cutoff to avoid singularity
        return 0.0
        
    # K factor in SI:
    # K = 4*pi*r_e^2 * m_e * c^2 * N_A (if using density)
    # Let's use the form: dE/dx = K * z^2 * (Z/A) * (1/beta^2) * [...] * rho
    # But here we are calculating per atom or assuming a density?
    # The prompt implies "continuous energy loss... based on local electron density".
    # If we use local electron density rho_e (electrons/m^3):
    # -dE/dx = (4*pi*e^4 / m_e*c^2) * (1/beta^2) * rho_e * [ln(...) - beta^2]
    
    # Classical electron radius r_e = e^2 / (4 pi eps0 m_e c^2)
    # Factor = 4 * pi * r_e^2 * m_e * c^2 = 4 * pi * (2.817e-15)^2 * 0.511 MeV
    # Let's use the explicit SI prefactor:
    # C_pre = 4 * pi * e^4 / (m_e * v^2) * rho_e ...
    
    # Let's use the standard formula with rho_e input?
    # The prompt says: "Calculated per step based on local electron density rho_e(r)"
    # So we need a version that takes rho_e.
    
    # Placeholder return for now, assuming standard density of Carbon for "bulk" approximation
    # or we implement the local density version.
    # Let's implement the density dependent version.
    return 0.0 # To be filled in `compute_energy_loss`

@njit(fastmath=True)
def compute_local_energy_loss(beta, rho_e, z_particle, I_target):
    """
    Computes dE/dx based on local electron density rho_e [electrons/m^3].
    Formula: -dE/dx = (4 pi e^4 / (m_e v^2)) * rho_e * ln(2 m_e v^2 / I)
    (Simplified Bohr/Bethe form for local density)
    """
    if beta < 1e-3:
        return 0.0
        
    v = beta * c
    v2 = v*v
    
    # Prefactor: 4 * pi * e^4 / (m_e * v^2) * (1 / (4 pi eps0)^2)
    # = (e^2 / (4 pi eps0)) * (4 pi e^2 / (4 pi eps0 m_e v^2))
    # = k_e * e^2 * 4 * pi / (m_e * v^2) * k_e ? No.
    
    # Let's use: 4 * pi * r_e^2 * m_e * c^2 * (1/beta^2) * rho_e
    r_e = 2.8179403227e-15
    prefactor = 4 * np.pi * r_e**2 * m_e * c**2 / (beta**2)
    
    # Log term
    # L = ln(2 * m_e * v^2 * gamma^2 / I) - beta^2
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    W_max = 2 * m_e * c**2 * beta**2 * gamma**2 # Approx for M >> m_e
    
    log_term = np.log(W_max / I_target) - beta**2
    
    if log_term < 0:
        log_term = 0.0
        
    dE_dx = prefactor * rho_e * log_term
    return dE_dx

@njit(fastmath=True)
def bremsstrahlung_prob(E, m, Z_target, dt):
    """
    Calculates probability of Bremsstrahlung emission in time dt.
    Approximate cross-section for high energy electrons.
    """
    # Very rough approximation for simulation "glow"
    # Sigma ~ Z^2 * alpha * r_e^2
    # Prob = Sigma * n * v * dt
    # Only relevant for light particles (electrons)
    if m > 2 * m_e: # Heavier than electron/positron
        return 0.0
        
    # Threshold energy check (e.g. > 1 MeV)
    if E < 1.6e-13:
        return 0.0
        
    # Probability proportional to Z^2 E
    return 1e-3 * Z_target**2 * dt # Placeholder scaling
