import numpy as np
from core.constants import mu_DT, hbar_c

def get_initial_wavepacket(r_grid, E_keV, r0, sigma):
    """
    Generate the initial Gaussian wavepacket for the Deuterium nucleus.
    
    Args:
        r_grid (np.ndarray): Radial grid points (fm).
        E_keV (float): Kinetic Energy in keV.
        r0 (float): Initial center position (fm).
        sigma (float): Width of the wavepacket (fm).
        
    Returns:
        np.ndarray: Normalized complex wavefunction psi(r).
    """
    # 1. Convert Energy to MeV
    E_MeV = E_keV * 1e-3
    
    # 2. Calculate Wavenumber k
    # k = sqrt(2 * mu * E) / hbar
    # Using units: mu in MeV/c^2, E in MeV, hbar_c in MeV*fm
    # k = sqrt(2 * (mu*c^2) * E) / (hbar*c)
    # mu_DT is already in MeV/c^2 (numerical value represents rest mass energy in MeV if c=1, 
    # but strictly it's mass. In energy formulas E = p^2/2m, so p = sqrt(2mE).
    # p = hbar * k => k = p / hbar = sqrt(2mE) / hbar = sqrt(2 * m * c^2 * E) / (hbar * c)
    
    k = np.sqrt(2 * mu_DT * E_MeV) / hbar_c
    
    # 3. Gaussian Envelope
    # psi_envelope = exp(-(r - r0)^2 / (2 * sigma^2))
    envelope = np.exp(-(r_grid - r0)**2 / (2 * sigma**2))
    
    # 4. Momentum Term (Incoming)
    # Incoming wave: exp(-i * k * r)
    momentum_term = np.exp(-1j * k * r_grid)
    
    # 5. Unnormalized Wavefunction
    psi = envelope * momentum_term
    
    # 6. Normalization
    # Integral |psi|^2 dr = 1
    # Numerical integration using trapezoidal rule or simple sum * dr
    dr = r_grid[1] - r_grid[0]
    norm_factor = np.sqrt(np.sum(np.abs(psi)**2) * dr)
    
    if norm_factor > 0:
        psi = psi / norm_factor
        
    return psi
