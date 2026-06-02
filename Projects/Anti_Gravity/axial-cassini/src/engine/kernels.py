import numpy as np
from numba import jit, njit
from src.physics.constants import k_e, G, c, hbar, fm, e

@njit(fastmath=True)
def get_relativistic_velocity(px, py, pz, m):
    """Calculates velocity vector from momentum and mass."""
    p2 = px*px + py*py + pz*pz
    E = np.sqrt(p2 * c*c + m*m * c*c*c*c)
    # v = pc^2 / E
    c2 = c*c
    vx = px * c2 / E
    vy = py * c2 / E
    vz = pz * c2 / E
    return vx, vy, vz

@njit(fastmath=True)
def coulomb_force(q1, q2, dx, dy, dz, r):
    """Calculates Coulomb force vector (F = k q1 q2 / r^2 * r_hat)."""
    if r < 1e-15: # Softening parameter to avoid singularity
        return 0.0, 0.0, 0.0
    mag = k_e * q1 * q2 / (r * r)
    fx = mag * (dx / r)
    fy = mag * (dy / r)
    fz = mag * (dz / r)
    return fx, fy, fz

@njit(fastmath=True)
def yukawa_force(g_sq, m_exchange, dx, dy, dz, r):
    """
    Calculates Yukawa force (derived from V = -g^2 exp(-mr)/r).
    F = -dV/dr = -g^2 * (1/r + m) * exp(-mr)/r * r_hat
    """
    if r < 1e-15:
        return 0.0, 0.0, 0.0
    
    # V(r) = -g^2 * exp(-m*r) / r
    # F(r) = - (g^2 * exp(-m*r) * (1 + m*r)) / r^2
    # Note: The sign depends on attractive/repulsive. Usually attractive for nuclear.
    # Here we assume g_sq includes the sign.
    
    factor = (1.0 + m_exchange * r)
    mag = -g_sq * np.exp(-m_exchange * r) * factor / (r * r)
    
    fx = mag * (dx / r)
    fy = mag * (dy / r)
    fz = mag * (dz / r)
    return fx, fy, fz

@njit(fastmath=True)
def woods_saxon_potential(r, V0, R, a):
    """Calculates Woods-Saxon potential energy."""
    return -V0 / (1.0 + np.exp((r - R) / a))

@njit(fastmath=True)
def woods_saxon_force(r, V0, R, a, dx, dy, dz):
    """
    Calculates force from Woods-Saxon potential.
    F = -dV/dr
    V = -V0 / (1 + exp((r-R)/a))
    dV/dr = V0 * exp((r-R)/a) * (1/a) / (1 + exp((r-R)/a))^2
    F = -dV/dr
    """
    if r < 1e-15:
        return 0.0, 0.0, 0.0
        
    exp_term = np.exp((r - R) / a)
    denom = (1.0 + exp_term)
    mag = - (V0 * exp_term) / (a * denom * denom)
    
    fx = mag * (dx / r)
    fy = mag * (dy / r)
    fz = mag * (dz / r)
    return fx, fy, fz

@njit(parallel=True, fastmath=True)
def compute_forces(positions, charges, masses, active_mask, n_particles):
    """
    Computes net force on all particles.
    Currently O(N^2) - suitable for small N (e.g. < 1000).
    For larger N, would need spatial hashing.
    """
    forces = np.zeros((n_particles, 3), dtype=np.float64)
    
    # Loop over all pairs
    for i in range(n_particles):
        if not active_mask[i]:
            continue
            
        fx_tot, fy_tot, fz_tot = 0.0, 0.0, 0.0
        
        for j in range(n_particles):
            if i == j or not active_mask[j]:
                continue
                
            dx = positions[i, 0] - positions[j, 0]
            dy = positions[i, 1] - positions[j, 1]
            dz = positions[i, 2] - positions[j, 2]
            r = np.sqrt(dx*dx + dy*dy + dz*dz)
            
            # EM Force
            f_em_x, f_em_y, f_em_z = coulomb_force(charges[i], charges[j], dx, dy, dz, r)
            fx_tot += f_em_x
            fy_tot += f_em_y
            fz_tot += f_em_z
            
            # Strong Force (simplified: only if close and nucleons)
            # This logic needs to be refined based on particle type, 
            # but for now we assume the caller handles type-specific logic 
            # or we add type arrays.
            # Placeholder for Strong Force integration
            
        forces[i, 0] = fx_tot
        forces[i, 1] = fy_tot
        forces[i, 2] = fz_tot
        
    return forces

@njit(fastmath=True)
def relativistic_verlet_step(positions, momenta, masses, charges, active_mask, dt, n_particles):
    """
    Performs one step of Relativistic Velocity-Verlet integration.
    
    1. p(t + dt/2) = p(t) + F(r(t)) * dt/2
    2. v(t + dt/2) = p(t + dt/2) c^2 / E
    3. r(t + dt) = r(t) + v(t + dt/2) * dt
    4. Recalculate F(r(t + dt))
    5. p(t + dt) = p(t + dt/2) + F(r(t + dt)) * dt/2
    """
    
    # 1. Half-step momentum update
    forces = compute_forces(positions, charges, masses, active_mask, n_particles)
    
    for i in range(n_particles):
        if active_mask[i]:
            momenta[i, 0] += forces[i, 0] * 0.5 * dt
            momenta[i, 1] += forces[i, 1] * 0.5 * dt
            momenta[i, 2] += forces[i, 2] * 0.5 * dt
            
    # 2 & 3. Position update
    for i in range(n_particles):
        if active_mask[i]:
            vx, vy, vz = get_relativistic_velocity(momenta[i, 0], momenta[i, 1], momenta[i, 2], masses[i])
            positions[i, 0] += vx * dt
            positions[i, 1] += vy * dt
            positions[i, 2] += vz * dt
            
    # 4. Recalculate forces
    forces_new = compute_forces(positions, charges, masses, active_mask, n_particles)
    
    # 5. Full-step momentum update
    for i in range(n_particles):
        if active_mask[i]:
            momenta[i, 0] += forces_new[i, 0] * 0.5 * dt
            momenta[i, 1] += forces_new[i, 1] * 0.5 * dt
            momenta[i, 2] += forces_new[i, 2] * 0.5 * dt

@njit(fastmath=True)
def compute_adaptive_dt(forces, momenta, masses, active_mask, n_particles, base_dt, min_dt, max_dt):
    """
    Calculates an adaptive time step based on the maximum force and velocity.
    dt ~ 1 / (|F|/m + |v|/r_scale)
    """
    max_accel = 0.0
    max_vel = 0.0
    
    for i in range(n_particles):
        if not active_mask[i]:
            continue
            
        # Calculate acceleration magnitude (F/m)
        fx = forces[i, 0]
        fy = forces[i, 1]
        fz = forces[i, 2]
        f_mag = np.sqrt(fx*fx + fy*fy + fz*fz)
        accel = f_mag / masses[i]
        if accel > max_accel:
            max_accel = accel
            
        # Calculate velocity magnitude
        vx, vy, vz = get_relativistic_velocity(momenta[i, 0], momenta[i, 1], momenta[i, 2], masses[i])
        v_mag = np.sqrt(vx*vx + vy*vy + vz*vz)
        if v_mag > max_vel:
            max_vel = v_mag
            
    # Heuristic for dt
    # We want dt such that dx = v*dt is small and dv = a*dt is small
    # Let's say we want to resolve 1 fm (1e-15 m) resolution when close
    
    if max_accel < 1e-20: # Effectively zero force
        return max_dt
        
    # Time to move 1 fm at current velocity
    t_vel = 1e-13 / (max_vel + 1e-5) # Relaxed scale
    
    # Time to change velocity significantly
    t_accel = 0.1 * c / (max_accel + 1e-5)
    
    target_dt = min(t_vel, t_accel)
    
    # Clamp
    if target_dt < min_dt:
        return min_dt
    if target_dt > max_dt:
        return max_dt
        
    return target_dt

