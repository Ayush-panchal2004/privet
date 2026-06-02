import numpy as np
from scipy.sparse import diags, eye, csr_matrix
from scipy.sparse.linalg import splu
from core.constants import hbar_c, mu_DT, dr

def run_simulation(psi_initial, potential_grid, dt, steps, snapshot_interval=50):
    """
    Evolve the wavefunction using the Crank-Nicolson method.
    
    Equation: (1 + i*dt/(2*hbar) * H) psi^{n+1} = (1 - i*dt/(2*hbar) * H) psi^n
    
    Args:
        psi_initial (np.ndarray): Initial wavefunction.
        potential_grid (np.ndarray): Potential V(r) on the grid (complex).
        dt (float): Time step (fm/c).
        steps (int): Number of time steps.
        snapshot_interval (int): Interval to yield the wavefunction.
        
    Yields:
        (int, np.ndarray): Step number and current wavefunction.
    """
    N = len(psi_initial)
    
    # 1. Construct Hamiltonian Matrix H
    # Kinetic Energy T = - (hbar^2 / 2*mu) * d^2/dr^2
    # Finite Difference: d^2/dr^2 psi_j = (psi_{j+1} - 2*psi_j + psi_{j-1}) / dr^2
    # T = - C * (D2 matrix)
    # C = hbar_c^2 / (2 * mu_DT * dr^2)
    # Note: hbar_c is used for hbar * c. In natural units c=1, so hbar = hbar_c.
    
    coeff = hbar_c**2 / (2 * mu_DT * dr**2)
    
    # Diagonals for T
    # Main diagonal: -2 * (-C) = 2*C
    # Off diagonals: 1 * (-C) = -C
    
    main_diag_T = 2 * coeff * np.ones(N)
    off_diag_T = -coeff * np.ones(N-1)
    
    # Potential Energy V
    # Diagonal matrix V_j
    main_diag_V = potential_grid
    
    # Total Hamiltonian H diagonals
    main_diag_H = main_diag_T + main_diag_V
    off_diag_H = off_diag_T
    
    # Construct Sparse Matrix H
    # diags format: [upper, main, lower]
    # offsets: [1, 0, -1]
    H = diags([off_diag_H, main_diag_H, off_diag_H], [1, 0, -1], shape=(N, N), format='csc')
    
    # 2. Crank-Nicolson Matrices
    # alpha = i * dt / (2 * hbar)
    alpha = 1j * dt / (2 * hbar_c)
    
    # Identity Matrix
    I = eye(N, format='csc')
    
    # LHS = (I + alpha * H)
    # RHS = (I - alpha * H)
    LHS = I + alpha * H
    RHS = I - alpha * H
    
    # 3. Pre-factorize LHS
    # Solve LHS * psi_new = RHS * psi_old
    # psi_new = LHS^(-1) * (RHS * psi_old)
    
    # Use splu for efficient solving
    lu = splu(LHS)
    
    psi = psi_initial.astype(np.complex128)
    
    # Yield initial state
    yield 0, psi
    
    # 4. Time Evolution Loop
    for step in range(1, steps + 1):
        # Matrix-Vector multiplication
        rhs_vec = RHS.dot(psi)
        
        # Solve linear system
        psi = lu.solve(rhs_vec)
        
        # Enforce Boundary Conditions (Dirichlet) explicitly if needed, 
        # though matrix structure (0 at boundaries if not included) usually handles it.
        # Our grid includes boundaries? 
        # If r_grid[0] is close to 0, psi[0] should be 0.
        # If we want strict 0 at indices 0 and N-1:
        psi[0] = 0.0
        psi[-1] = 0.0
        
        if step % snapshot_interval == 0:
            yield step, psi
