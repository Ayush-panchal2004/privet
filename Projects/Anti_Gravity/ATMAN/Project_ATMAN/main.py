import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import os
from core.constants import R_max, N_points, dr, dt, V0
from core.potential import get_potential
from simulation.wavepacket import get_initial_wavepacket
from simulation.evolution import run_simulation

def main():
    print("Initializing Project ATMAN Simulation...")
    
    # 1. Setup Grid and Potential
    r_grid = np.linspace(dr, R_max, N_points) # Avoid r=0 for potential stability if needed, or use 0..R
    # Note: constants.py defines dr = R_max / N_points. 
    # If we want N points, linspace(0, R, N) might have dr slightly different if not careful.
    # Let's stick to consistent dr.
    # r[i] = (i+1)*dr usually for Dirichlet at 0? Or i*dr?
    # Let's use linspace for simplicity, ensuring dr is close.
    r_grid = np.linspace(0, R_max, N_points)
    
    # Get Potential
    V_complex = get_potential(r_grid)
    V_real = V_complex.real
    
    # 2. Initialize Wavepacket
    E_keV = 25.0
    r0 = 60.0
    sigma = 4.0
    
    print(f"Generating Wavepacket: E={E_keV} keV, r0={r0} fm, sigma={sigma} fm")
    psi = get_initial_wavepacket(r_grid, E_keV, r0, sigma)
    
    # 3. Run Simulation
    total_steps = 4000
    snapshot_interval = 50
    
    print(f"Starting Time Evolution: {total_steps} steps, dt={dt} fm/c")
    
    # Storage for animation
    snapshots = []
    fusion_probs = []
    times = []
    
    sim_generator = run_simulation(psi, V_complex, dt, total_steps, snapshot_interval)
    
    for step, psi_current in sim_generator:
        # Calculate Norm (Survival Probability)
        # Norm = sum |psi|^2 * dr
        norm = np.sum(np.abs(psi_current)**2) * dr
        
        # Fusion Probability (Absorption)
        # P_fusion = 1 - Norm
        # (Assuming loss of norm is due to imaginary potential absorption)
        p_fusion = 1.0 - norm
        
        time = step * dt
        
        snapshots.append(psi_current.copy())
        fusion_probs.append(p_fusion)
        times.append(time)
        
        if step % 500 == 0:
            print(f"Step {step}/{total_steps}: P_fusion = {p_fusion:.6e}")
            
    print("Simulation Complete. Generating Animation...")
    
    # 4. Visualization
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 12))
    
    # Top Panel: Wavefunction and Potential
    # Scale Potential to fit on same axis or use twinx. 
    # Potential is ~ -50 MeV. Psi^2 is ~ 0.1-0.5?
    # Let's use twinx for Potential.
    
    ax1.set_title(f"D-T Collision (E = {E_keV} keV)")
    ax1.set_xlabel("Radius (fm)")
    ax1.set_ylabel("Probability Density |ψ|²")
    ax1.set_xlim(0, R_max)
    ax1.set_ylim(0, np.max(np.abs(snapshots[0])**2) * 1.5)
    
    ax1_pot = ax1.twinx()
    ax1_pot.set_ylabel("Potential (MeV)", color='red')
    ax1_pot.plot(r_grid, V_real, 'r-', alpha=0.3, label='Re(V)')
    ax1_pot.tick_params(axis='y', labelcolor='red')
    # Ensure barrier is visible
    ax1_pot.set_ylim(-60, 5) 
    
    line_psi, = ax1.plot([], [], 'b-', linewidth=2, label='|ψ|²')
    
    # Bottom Panel: Fusion Probability
    ax2.set_title("Fusion Probability (Absorption)")
    ax2.set_xlabel("Time (fm/c)")
    ax2.set_ylabel("P_fusion")
    ax2.set_xlim(0, total_steps * dt)
    ax2.set_ylim(0, max(max(fusion_probs)*1.1, 1e-6))
    
    line_prob, = ax2.plot([], [], 'g-', linewidth=2, label='P_fusion')
    
    def init():
        line_psi.set_data([], [])
        line_prob.set_data([], [])
        return line_psi, line_prob
    
    def update(frame):
        psi_t = snapshots[frame]
        t_current = times[frame]
        p_current = fusion_probs[:frame+1]
        t_history = times[:frame+1]
        
        # Update Psi
        density = np.abs(psi_t)**2
        line_psi.set_data(r_grid, density)
        
        # Update Probability
        line_prob.set_data(t_history, p_current)
        
        ax1.set_title(f"D-T Collision (E = {E_keV} keV) - Time: {t_current:.1f} fm/c")
        
        return line_psi, line_prob
        
    ani = animation.FuncAnimation(fig, update, frames=len(snapshots), init_func=init, blit=True)
    
    output_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'fusion_event_25keV.mp4')
    
    # Save as mp4 (requires ffmpeg) or gif
    try:
        ani.save(output_path, fps=15, extra_args=['-vcodec', 'libx264'])
        print(f"Animation saved to {output_path}")
    except Exception as e:
        print(f"MP4 save failed: {e}. Trying GIF...")
        output_path_gif = output_path.replace('.mp4', '.gif')
        ani.save(output_path_gif, writer='pillow', fps=15)
        print(f"Animation saved to {output_path_gif}")

if __name__ == "__main__":
    main()
