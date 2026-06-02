import numpy as np
import matplotlib
# Force TkAgg backend for separate window popup
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.gridspec as gridspec
import os
from core.constants import R_max, N_points, dr, dt, V0
from core.potential import get_potential
from simulation.wavepacket import get_initial_wavepacket
from simulation.evolution import run_simulation

def main():
    print("Initializing Project ATMAN Mission Control...")
    
    # --- Simulation Setup ---
    r_grid = np.linspace(0, R_max, N_points)
    V_complex = get_potential(r_grid)
    V_real = V_complex.real
    
    # Initial Wavepacket
    E_keV = 25.0
    r0 = 60.0
    sigma = 4.0
    psi = get_initial_wavepacket(r_grid, E_keV, r0, sigma)
    
    # Updated Timing
    total_steps = 10000 # Increased for longer duration
    snapshot_interval = 50 # Increased for smoothness
    
    print("Pre-computing Simulation Data...")
    
    # History Storage
    history_psi = []
    history_prob = []
    history_r = []
    history_t = []
    
    sim_generator = run_simulation(psi, V_complex, dt, total_steps, snapshot_interval)
    
    for step, psi_current in sim_generator:
        # 1. Fusion Probability
        norm = np.sum(np.abs(psi_current)**2) * dr
        p_fusion = 1.0 - norm
        
        # 2. Expectation Value <r>
        density = np.abs(psi_current)**2
        current_norm = np.sum(density) * dr
        if current_norm > 1e-6:
            exp_r = np.sum(r_grid * density) * dr / current_norm
        else:
            exp_r = 0.0 # Packet absorbed
            
        time = step * dt
        
        history_psi.append(psi_current.copy())
        history_prob.append(p_fusion)
        history_r.append(exp_r)
        history_t.append(time)
        
        if step % 1000 == 0:
            print(f"Computed Step {step}/{total_steps}")
            
    print("Simulation Complete. Launching Dashboard...")
    
    # --- Visualization Setup ---
    plt.style.use('dark_background')
    fig = plt.figure(figsize=(14, 9))
    
    # Window Management
    try:
        mng = plt.get_current_fig_manager()
        mng.set_window_title("PROJECT ATMAN - LIVE MONITOR")
        # Attempt to maximize window (backend dependent)
        try:
            mng.window.state('zoomed') # TkAgg on Windows
        except:
            try:
                mng.resize(*mng.window.maxsize())
            except:
                pass
    except Exception as e:
        print(f"Window management warning: {e}")

    gs = gridspec.GridSpec(3, 2, height_ratios=[3, 1, 0.2])
    
    # 1. Main Screen (Top) - Spans both columns
    ax_main = fig.add_subplot(gs[0, :])
    ax_main.set_title(f"REAL-TIME QUANTUM DYNAMICS MONITOR [E={E_keV} keV]", color='#00ff00', fontsize=14)
    ax_main.set_xlabel("Radial Distance (fm)")
    ax_main.set_ylabel("Probability Density")
    ax_main.set_xlim(0, R_max)
    ax_main.set_ylim(0, np.max(np.abs(history_psi[0])**2) * 1.5)
    ax_main.grid(True, alpha=0.2)
    
    # Potential Overlay
    ax_pot = ax_main.twinx()
    ax_pot.set_ylabel("Potential (MeV)", color='red')
    ax_pot.plot(r_grid, V_real, 'r-', alpha=0.3, linewidth=1)
    ax_pot.set_ylim(-60, 10)
    ax_pot.tick_params(axis='y', labelcolor='red')
    
    # Wavefunction Line
    line_wave, = ax_main.plot([], [], 'c-', linewidth=2, label='Quantum Wave', alpha=0.8)
    
    # Classical Particle (Yellow Dot)
    particle_dot, = ax_main.plot([], [], 'yo', markersize=8, label='Classical Particle', markeredgecolor='black')
    
    # Nuclei Visualization
    # Target (Tritium): 3 dots at r=0 (Static)
    ax_main.plot([0, 0.5, -0.5], [0, 0.01, 0.01], 'wo', markersize=5, alpha=0.5) 
    ax_main.text(1.0, 0.02, "Tritium Target", color='white', fontsize=10)
    
    # Projectile (Deuterium): Moving cluster
    projectile_dots, = ax_main.plot([], [], 'mo', markersize=6, label='Deuterium Nucleus')
    
    ax_main.legend(loc='upper right')
    
    # 2. Monitor 1 (Bottom Left) - Fusion Probability
    ax_prob = fig.add_subplot(gs[1, 0])
    ax_prob.set_title("FUSION PROBABILITY", color='#00ff00', fontsize=10)
    ax_prob.set_xlabel("Time (fm/c)")
    ax_prob.set_ylabel("P_fusion")
    ax_prob.set_xlim(0, total_steps * dt)
    ax_prob.set_ylim(0, 0.3) 
    ax_prob.grid(True, alpha=0.2)
    line_prob, = ax_prob.plot([], [], 'g-', linewidth=2)
    
    # 3. Monitor 2 (Bottom Right) - Separation Distance
    ax_dist = fig.add_subplot(gs[1, 1])
    ax_dist.set_title("SEPARATION DISTANCE", color='#00ff00', fontsize=10)
    ax_dist.set_xlabel("Time (fm/c)")
    ax_dist.set_ylabel("<r> (fm)")
    ax_dist.set_xlim(0, total_steps * dt)
    ax_dist.set_ylim(0, r0 + 10)
    ax_dist.grid(True, alpha=0.2)
    line_dist, = ax_dist.plot([], [], 'y-', linewidth=2)
    
    # 4. Status Bar (Bottom)
    ax_status = fig.add_subplot(gs[2, :])
    ax_status.axis('off')
    status_text = ax_status.text(0.5, 0.5, "STATUS: INITIALIZING", 
                                 ha='center', va='center', fontsize=16, 
                                 color='white', fontweight='bold',
                                 bbox=dict(facecolor='black', edgecolor='#00ff00', boxstyle='round,pad=0.5'))
    
    def init():
        line_wave.set_data([], [])
        particle_dot.set_data([], [])
        projectile_dots.set_data([], [])
        line_prob.set_data([], [])
        line_dist.set_data([], [])
        return line_wave, particle_dot, projectile_dots, line_prob, line_dist, status_text
    
    def update(frame):
        # Data
        psi = history_psi[frame]
        t = history_t[frame]
        prob = history_prob[:frame+1]
        dist = history_r[:frame+1]
        t_hist = history_t[:frame+1]
        r_curr = history_r[frame]
        
        # Wave
        density = np.abs(psi)**2
        line_wave.set_data(r_grid, density)
        
        # Particle
        particle_dot.set_data([r_curr], [np.max(density)/2]) 
        
        # Projectile Nucleus (Deuterium - 2 dots)
        proj_x = [r_curr - 0.5, r_curr + 0.5]
        proj_y = [0, 0] 
        projectile_dots.set_data(proj_x, proj_y)
        
        # Monitors
        line_prob.set_data(t_hist, prob)
        line_dist.set_data(t_hist, dist)
        
        # Status Logic
        if r_curr > 20:
            status = "STATUS: BEAM APPROACHING"
            color = 'white'
        elif r_curr > 10: # Changed from 5 to 10 as requested
            status = "STATUS: BEAM APPROACHING" # Keep approaching until < 10
            color = 'white'
        elif r_curr <= 10 and r_curr > 5:
             status = "STATUS: INTERACTION ZONE"
             color = 'yellow'
        elif r_curr <= 5 and prob[-1] < 0.1:
            status = "STATUS: TUNNELING / SCATTERING"
            color = 'orange'
        else:
            status = "STATUS: FUSION REACTION DETECTED"
            color = 'red'
            
        status_text.set_text(status)
        status_text.set_color(color)
        status_text.set_bbox(dict(facecolor='black', edgecolor=color, boxstyle='round,pad=0.5'))
        
        return line_wave, particle_dot, projectile_dots, line_prob, line_dist, status_text
        
    ani = animation.FuncAnimation(fig, update, frames=len(history_psi), init_func=init, blit=False, interval=50)
    
    print("Live Dashboard Active. Close window to exit.")
    plt.show()

if __name__ == "__main__":
    main()
