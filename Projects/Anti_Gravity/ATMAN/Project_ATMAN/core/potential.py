import numpy as np
from .constants import V0, W0, a_ws, R_ws, Z_D, Z_T, e_sq

def get_potential(r_grid):
    """
    Calculate the complex optical potential for the D-T system.
    
    V_total(r) = V_Coulomb(r) + V_Nuclear(r)
    
    V_Coulomb(r) = Z_D * Z_T * e^2 / r  (for r > 0)
    V_Nuclear(r) = - (V0 + i*W0) * f(r)
    f(r) = 1 / (1 + exp((r - R_ws)/a_ws))
    
    Args:
        r_grid (np.ndarray): Array of radial grid points.
        
    Returns:
        np.ndarray: Complex potential array.
    """
    # Woods-Saxon Form Factor
    # Use np.exp with care for large arguments to avoid overflow, though r is usually positive and modest.
    # r_grid is expected to be positive.
    
    # Avoid division by zero in Coulomb term
    # We assume r_grid[0] might be 0 or close to it.
    # If r=0, Coulomb is infinite. We can clamp or handle it.
    # Usually in grid methods, we avoid r=0 or set V to a large number.
    
    # Coulomb Potential
    # Use Uniform Sphere approximation for r < R_ws to avoid singularity and represent finite nuclear size
    # V_c(r) = (Z1 Z2 e^2 / 2 R_c) * (3 - (r/R_c)^2) for r < R_c
    # V_c(r) = Z1 Z2 e^2 / r for r >= R_c
    
    v_coulomb = np.zeros_like(r_grid, dtype=np.float64)
    R_c = R_ws # Charge radius approx equal to potential radius
    
    # Mask for inside and outside
    mask_inside = r_grid < R_c
    mask_outside = ~mask_inside
    
    # Inside: Uniform Sphere
    const_term = (Z_D * Z_T * e_sq) / (2 * R_c)
    v_coulomb[mask_inside] = const_term * (3 - (r_grid[mask_inside] / R_c)**2)
    
    # Outside: Point Charge
    # Avoid division by zero if R_c is somehow 0 (unlikely) or if grid has 0 in outside (impossible if R_c > 0)
    v_coulomb[mask_outside] = (Z_D * Z_T * e_sq) / r_grid[mask_outside]
    
    # Nuclear Woods-Saxon
    # f(r)
    arg = (r_grid - R_ws) / a_ws
    # Clip arg to avoid overflow in exp
    arg = np.clip(arg, -100, 100) 
    f_r = 1.0 / (1.0 + np.exp(arg))
    
    v_nuclear = - (V0 + 1j * W0) * f_r
    
    return v_coulomb + v_nuclear
