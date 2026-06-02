import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# --- 1. Define Physical Constants ---
k_e = 8.9875e9  # Coulomb's constant (N·m²/C²)
q_alpha = 2 * 1.602e-19  # Charge of alpha particle (+2e)
q_carbon = 6 * 1.602e-19  # Charge of Carbon nucleus (+6e)
m_alpha = 6.644e-27  # Mass of alpha particle (kg)


# --- 2. Define the Physics (The Equation of Motion) ---
def calculate_derivatives(t, state):
    """
    Calculates the derivatives for the ODE solver.
    'state' is a 1D array: [x, y, vx, vy]
    Returns a 1D array: [vx, vy, ax, ay]
    """
    # Unpack the state vector
    x, y, vx, vy = state

    # Calculate distance 'r' from the origin (where C-12 is)
    r = np.sqrt(x ** 2 + y ** 2)

    # Avoid division by zero if r is tiny
    if r < 1e-15:
        return [vx, vy, 0, 0]

    # Calculate the magnitude of the Coulomb force
    F_mag = (k_e * q_alpha * q_carbon) / (r ** 2)

    # Calculate the components of the force (Fx = F * (x/r))
    Fx = F_mag * (x / r)
    Fy = F_mag * (y / r)

    # Calculate acceleration (a = F/m)
    ax = Fx / m_alpha
    ay = Fy / m_alpha

    # Return the derivatives [dx/dt, dy/dt, dvx/dt, dvy/dt]
    return [vx, vy, ax, ay]


# --- 3. Set Up Simulation Parameters ---

# Initial energy of the alpha particle (e.g., 5 MeV)
E_joules = 5 * 1.602e-13
v0 = np.sqrt(2 * E_joules / m_alpha)  # Initial speed (v = sqrt(2E/m))

# Impact parameter 'b' (how far off-center it starts)
# This is the most important parameter to change!
impact_parameter_b = 5e-15  # 5 femtometers

# Initial state: [x, y, vx, vy]
# Start far away (e.g., -50 fm) so the force is initially zero
r_start = -50e-15
state_initial = [r_start, impact_parameter_b, v0, 0]

# Time span for the simulation
t_start = 0
# Estimate end time (t = 2 * |r_start| / v0)
t_end = 2 * abs(r_start) / v0 * 2  # Multiply by 2 for a safe margin
t_span = [t_start, t_end]
t_points = np.linspace(t_start, t_end, 500)  # 500 points for a smooth plot

print(f"Simulating particle with v0 = {v0:.2e} m/s")
print(f"Impact Parameter b = {impact_parameter_b * 1e15:.2f} fm")

# --- 4. Run the Simulation (The "Solver") ---
# 'solve_ivp' is the "magic" part. It's like your C loop,
# but it uses a sophisticated algorithm (RK45 by default)
# to solve the differential equation defined in 'calculate_derivatives'.
solution = solve_ivp(
    fun=calculate_derivatives,
    t_span=t_span,
    y0=state_initial,
    t_eval=t_points,
    method='RK45'
)

# Extract the results
x_traj = solution.y[0]
y_traj = solution.y[1]

print("Simulation complete. Plotting...")

# --- 5. Plot the Results with Matplotlib ---
plt.figure(figsize=(10, 8))

# Plot the trajectory of the alpha particle
plt.plot(x_traj * 1e15, y_traj * 1e15, label='Alpha Particle Trajectory')

# Plot the Carbon nucleus at the origin
plt.plot(0, 0, 'ro', markersize=10, label='Carbon-12 Nucleus')

# Make the plot look nice
plt.title(f'Rutherford Scattering (b = {impact_parameter_b * 1e15:.2f} fm)')
plt.xlabel('x position (femtometers)')
plt.ylabel('y position (femtometers)')
plt.legend()
plt.grid(True)
plt.axis('equal')  # Ensures x and y axes have the same scale
plt.show()