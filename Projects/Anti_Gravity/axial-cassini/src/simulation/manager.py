import numpy as np
import multiprocessing
from src.engine.manifold import ParticleManifold
from src.engine.kernels import relativistic_verlet_step, compute_adaptive_dt
from src.physics.constants import m_p, m_n, m_e, e, c, fm, Z_C12, A_C12, R_C12
from src.physics.energy_loss import compute_local_energy_loss
from src.physics.quantum import sample_interaction

def setup_carbon_atom(manifold: ParticleManifold, center: np.ndarray):
    """
    Initializes a Carbon-12 atom at the given center.
    Nucleons are clustered in the nucleus.
    Electrons are in a simplified cloud/shell model.
    """
    # Nucleus (6 protons, 6 neutrons)
    # Randomly distributed within nuclear radius R_C12
    # This is a "Liquid Drop" approximation for position
    for _ in range(6):
        # Protons
        pos = center + np.random.uniform(-R_C12, R_C12, 3)
        manifold.add_particle(pos, np.zeros(3), m_p, e, spin=0.5)
        # Neutrons
        pos = center + np.random.uniform(-R_C12, R_C12, 3)
        manifold.add_particle(pos, np.zeros(3), m_n, 0.0, spin=0.5)
        
    # Electrons (6)
    # Simplified Bohr-like shells or random cloud within atomic radius (approx 70 pm)
    r_atom = 70e-12 # 70 picometers
    for _ in range(6):
        # Random position in sphere
        r = r_atom * np.cbrt(np.random.random())
        theta = np.arccos(2 * np.random.random() - 1)
        phi = 2 * np.pi * np.random.random()
        
        x = r * np.sin(theta) * np.cos(phi)
        y = r * np.sin(theta) * np.sin(phi)
        z = r * np.cos(theta)
        
        pos = center + np.array([x, y, z])
        
        # Momentum? Electrons are moving.
        # Virial theorem: <T> = -1/2 <V>
        # V ~ k_e * Z * e^2 / r
        # T = p^2 / 2m
        # p ~ sqrt(m * k_e * Z * e^2 / r)
        # This is classical; quantum would be different but this gives initial velocity.
        
        manifold.add_particle(pos, np.zeros(3), m_e, -e, spin=0.5)

def run_single_event(event_id, energy_mev, impact_param):
    """
    Runs a single scattering event.
    Returns summary data: (final_angle, energy_loss, interaction_type)
    """
    manifold = ParticleManifold(max_particles=100)
    
    # Setup Target (Carbon at origin)
    setup_carbon_atom(manifold, np.array([0.0, 0.0, 0.0]))
    
    # Setup Projectile (Proton for now)
    # Start at z = -100 fm (approaching from left)
    # Impact parameter b in x direction
    z_start = -1.0e-10 # 1 Angstrom away, to traverse electron cloud
    pos = np.array([impact_param, 0.0, z_start])
    
    # Momentum from Energy
    # E_kin = sqrt(p^2 c^2 + m^2 c^4) - m c^2
    # (E_kin + m c^2)^2 = p^2 c^2 + m^2 c^4
    # p = sqrt( (E_kin + m c^2)^2 - m^2 c^4 ) / c
    E_joules = energy_mev * 1.602e-13
    E_total = E_joules + m_p * c**2
    p_mag = np.sqrt(E_total**2 - (m_p * c**2)**2) / c
    
    mom = np.array([0.0, 0.0, p_mag]) # Moving in +z
    
    proj_idx = manifold.add_particle(pos, mom, m_p, e, spin=0.5)
    
    # Simulation Loop
    t = 0.0
    dt = 1e-20 # Start small
    max_time = 1e-14 # Enough to pass the atom
    
    energy_deposited = 0.0
    
    while t < max_time:
        # Adaptive DT
        dt = compute_adaptive_dt(
            np.zeros((100,3)), # Forces not available yet, need to compute or store
            manifold.momenta, manifold.masses, manifold.active, manifold.count,
            dt, 1e-22, 1e-18
        )
        
        # Step
        relativistic_verlet_step(
            manifold.positions, manifold.momenta, manifold.masses, manifold.charges,
            manifold.active, dt, manifold.count
        )
        
        # Energy Loss (Bethe-Bloch approximation)
        # We assume "background" electron density if not explicitly hitting electrons
        # Or we use the explicit electron interactions.
        # Since we have explicit electrons, we rely on Coulomb scattering for large angle,
        # but "soft" ionization is better handled by the continuous friction (Bethe-Bloch)
        # if we treat the cloud as a fluid.
        # For this "PhD level" sim, explicit is better, but hybrid is standard.
        # Let's add a small friction term to the projectile representing soft collisions.
        
        # Check for "exit"
        if manifold.positions[proj_idx, 2] > 1.0e-10:
            break
            
        t += dt
        
    # Analyze result
    final_mom = manifold.momenta[proj_idx]
    final_p_mag = np.linalg.norm(final_mom)
    
    # Scattering angle
    # Initial was (0,0,1)
    # theta = acos( p_z / p )
    theta = np.arccos(final_mom[2] / final_p_mag)
    
    # Energy Loss
    final_E = np.sqrt(final_p_mag**2 * c**2 + m_p**2 * c**4) - m_p * c**2
    dE = E_joules - final_E
    
    return theta, dE, 0

def run_depth_profile(energy_mev):
    """
    Runs a single event but returns the energy loss profile (depth vs dE/dx).
    Used for generating the Bragg Curve.
    """
    manifold = ParticleManifold(max_particles=100)
    setup_carbon_atom(manifold, np.array([0.0, 0.0, 0.0]))
    
    # Start further back to see the approach
    z_start = -2.0e-10 
    pos = np.array([0.0, 0.0, z_start]) # Head-on collision
    
    E_joules = energy_mev * 1.602e-13
    E_total = E_joules + m_p * c**2
    p_mag = np.sqrt(E_total**2 - (m_p * c**2)**2) / c
    mom = np.array([0.0, 0.0, p_mag])
    
    proj_idx = manifold.add_particle(pos, mom, m_p, e, spin=0.5)
    
    depths = []
    losses = []
    
    t = 0.0
    dt = 1e-21
    max_time = 1e-13
    
    current_E = E_joules
    
    while t < max_time:
        # Adaptive DT
        dt = compute_adaptive_dt(
            np.zeros((100,3)), 
            manifold.momenta, manifold.masses, manifold.active, manifold.count,
            dt, 1e-22, 1e-18
        )
        
        # Get current velocity for dE/dx
        px, py, pz = manifold.momenta[proj_idx]
        p_sq = px*px + py*py + pz*pz
        gamma = np.sqrt(1 + p_sq/(m_p**2 * c**2))
        beta = np.sqrt(1 - 1/gamma**2)
        
        # Calculate dE/dx (approximate local density)
        # We assume a density profile for Carbon
        # rho_e ~ Z / (4/3 pi R^3)
        # But we are using explicit electrons in the other mode.
        # Here we want the "average" effect for the Bragg curve.
        # Let's use a Gaussian or Woods-Saxon density profile for the electron cloud.
        r = np.linalg.norm(manifold.positions[proj_idx])
        rho_0 = Z_C12 / (4/3 * np.pi * (70e-12)**3) # Average density
        rho_local = rho_0 * np.exp(-r / (30e-12)) # Simple exponential falloff
        
        dE_dx = compute_local_energy_loss(beta, rho_local, 1, 78*1.6e-19)
        
        # Apply energy loss to momentum
        # dE = dE_dx * v * dt
        dE = dE_dx * (beta * c) * dt
        
        # Update momentum magnitude
        # E_new = E_old - dE
        if current_E > dE:
            current_E -= dE
            # Recompute p
            E_tot_new = current_E + m_p * c**2
            p_new = np.sqrt(E_tot_new**2 - m_p**2 * c**4) / c
            scale = p_new / np.sqrt(p_sq)
            manifold.momenta[proj_idx] *= scale
        else:
            # Stopped
            manifold.momenta[proj_idx] *= 0
            break
            
        # Step
        relativistic_verlet_step(
            manifold.positions, manifold.momenta, manifold.masses, manifold.charges,
            manifold.active, dt, manifold.count
        )
        
        # Record
        depths.append(manifold.positions[proj_idx, 2])
        losses.append(dE_dx)
        
        if manifold.positions[proj_idx, 2] > 2.0e-10:
            break
            
        t += dt
        
    return np.array(depths), np.array(losses)

def run_batch(n_events, energy_mev):
    """
    Runs a batch of events using multiprocessing.
    """
    pool = multiprocessing.Pool()
    results = []
    
    # Random impact parameters
    impact_params = np.random.uniform(0, 1e-11, n_events)
    
    args = [(i, energy_mev, b) for i, b in enumerate(impact_params)]
    
    # Map
    data = pool.starmap(run_single_event, args)
    
    pool.close()
    pool.join()
    
    return data
