import numpy as np
from numba import njit
from src.physics.constants import m_p, m_n, m_alpha, m_e, c

@njit(fastmath=True)
def get_spallation_products(E_kin, target_Z, target_A):
    """
    Returns the products of a spallation event.
    For C12 (Z=6, A=12) + p -> p + 3 alpha
    Returns: count, masses, charges, momenta_factors
    """
    # Simplified model: Carbon breakup into 3 alphas
    # 12C -> 3 * 4He
    # Q value = mass_C12 - 3*mass_alpha
    # mass_C12 = 12.0 u (exact by def)
    # mass_alpha = 4.0015 u
    # Q = 12 - 12.0045 = -0.0045 u = -4.2 MeV (Endothermic)
    # Actually binding energy is 7.27 MeV per alpha separation? 
    # No, 12C -> 3 alpha is -7.27 MeV.
    
    # We assume the incident particle transfers enough energy.
    
    # Products: 3 alphas
    n_products = 3
    masses = np.array([m_alpha, m_alpha, m_alpha], dtype=np.float64)
    charges = np.array([2.0, 2.0, 2.0], dtype=np.float64) * 1.602e-19
    
    # Momenta distribution is complex (phase space).
    # We return placeholders to be randomized by the caller.
    return n_products, masses, charges

@njit(fastmath=True)
def get_decay_products(isotope_Z, isotope_A):
    """
    Returns decay products for a given isotope.
    Example: 13N -> 13C + e+ + nu_e
    """
    if isotope_Z == 7 and isotope_A == 13: # Nitrogen-13
        # Beta+ decay
        # Products: 13C, Positron, Neutrino
        # We simulate the positron and Carbon recoil. Neutrino is lost energy.
        n_products = 2
        masses = np.array([13.0 * 1.66e-27, m_e], dtype=np.float64) # Approx 13C mass
        charges = np.array([6.0, 1.0], dtype=np.float64) * 1.602e-19
        return n_products, masses, charges
        
    return 0, np.zeros(1), np.zeros(1)
