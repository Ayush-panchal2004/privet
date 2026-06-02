import numpy as np
import matplotlib.pyplot as plt
import sys
import os

# Ensure we can import core
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.constants import R_max, N_points, e_sq, Z_D, Z_T, V0, W0
from core.potential import get_potential

def verify_physics():
    print("Verifying Physics...")
    
    # 1. Setup Grid
    r = np.linspace(1e-3, R_max, N_points) # Start slightly offset from 0
    
    # 2. Get Potential
    V = get_potential(r)
    
    # 3. Analyze Features
    # Coulomb Barrier: Max of Real part
    V_real = V.real
    barrier_idx = np.argmax(V_real)
    barrier_r = r[barrier_idx]
    barrier_height = V_real[barrier_idx]
    
    print(f"Coulomb Barrier Height: {barrier_height:.4f} MeV at {barrier_r:.4f} fm")
    
    # Potential Well: Min of Real part (usually at r=0 or near it for WS)
    well_idx = np.argmin(V_real)
    well_depth = V_real[well_idx]
    print(f"Potential Well Depth: {well_depth:.4f} MeV")
    
    # 4. Plot
    plt.figure(figsize=(10, 6))
    plt.plot(r, V.real, 'b-', label='Re(V) - Nuclear + Coulomb', linewidth=2)
    plt.plot(r, V.imag, 'r--', label='Im(V) - Absorption', linewidth=2)
    
    # Mark Barrier
    plt.plot(barrier_r, barrier_height, 'ko', label='Coulomb Barrier')
    plt.annotate(f'{barrier_height:.1f} MeV', 
                 xy=(barrier_r, barrier_height), 
                 xytext=(barrier_r+5, barrier_height+5),
                 arrowprops=dict(facecolor='black', shrink=0.05))
                 
    # Mark Well
    plt.plot(r[well_idx], well_depth, 'go', label='Potential Well')
    
    plt.title('D-T Interaction Potential (Woods-Saxon + Coulomb)')
    plt.xlabel('Radius (fm)')
    plt.ylabel('Potential (MeV)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.ylim(min(well_depth*1.1, -60), max(barrier_height*1.5, 2))
    
    output_path = os.path.join(os.path.dirname(__file__), 'potential_verification.png')
    plt.savefig(output_path)
    print(f"Plot saved to {output_path}")
    # plt.show() # Non-blocking for automation

if __name__ == "__main__":
    verify_physics()
