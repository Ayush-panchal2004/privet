import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, RadioButtons

# Constants
hbar = 1.0
m = 1.0

# Simulation grid
x_min, x_max = -100, 100
Nx = 2048
x = np.linspace(x_min, x_max, Nx)
dx = x[1] - x[0]
dt = 0.005
Nt = 500

# Define materials with potential barrier (height in eV, width in nm approx)
materials = {
    "None (0 eV)": (0.0, 0.0),
    "Wood (5 eV)": (5.0, 5.0),
    "Iron (15 eV)": (15.0, 2.0),
    "Semiconductor (1 eV)": (1.0, 8.0)
}

# Define initial wavepacket function
def gaussian_wavepacket(x, x0, k0, sigma):
    norm = (1 / (sigma * np.sqrt(np.pi)))**0.5
    return norm * np.exp(- (x - x0)**2 / (2 * sigma**2) + 1j * k0 * x)

# Crank-Nicolson matrices (tridiagonal system)
def crank_nicolson_matrix(V, dx, dt):
    a = 1j * hbar * dt / (2 * m * dx**2)
    b = 1j * dt / (2 * hbar)
    main_diag = 1 + 2*a + b * V
    off_diag = -a * np.ones(Nx-1)
    A = np.diag(main_diag) + np.diag(off_diag, -1) + np.diag(off_diag, 1)
    B = np.diag(1 - 2*a - b * V) + np.diag(a * np.ones(Nx-1), -1) + np.diag(a * np.ones(Nx-1), 1)
    return A, B

# Initial potential
def create_potential(material_key):
    V0, width = materials[material_key]
    V = np.zeros_like(x)
    if V0 > 0:
        center = 0
        left = center - width/2
        right = center + width/2
        V[(x >= left) & (x <= right)] = V0
    return V, V0

# Initial wavepacket parameters
x0, sigma = -40.0, 5.0
k0 = 5.0
V, V0 = create_potential("Wood (5 eV)")
A, B = crank_nicolson_matrix(V, dx, dt)
psi = gaussian_wavepacket(x, x0, k0, sigma)
psi /= np.linalg.norm(psi)

# Compute initial energy of the wavepacket
def compute_energy(k0):
    return (hbar**2 * k0**2) / (2 * m)

# Figure setup
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.35)
line, = ax.plot(x, np.abs(psi)**2, lw=2)
V_line, = ax.plot(x, V / max(1e-10, np.max(V)) * np.max(np.abs(psi)**2), 'r--', lw=1)
ax.set_ylim(0, 0.2)
ax.set_xlim(x_min, x_max)
title = ax.set_title(f"Wavepacket Tunneling | Energy ≈ {compute_energy(k0):.2f} eV | Barrier: {V0} eV")

# Sliders
ax_k0 = plt.axes([0.25, 0.22, 0.65, 0.03])
k0_slider = Slider(ax_k0, 'Momentum (k₀)', 1.0, 20.0, valinit=k0)

ax_speed = plt.axes([0.25, 0.18, 0.65, 0.03])
speed_slider = Slider(ax_speed, 'Play Speed', 10, 200, valinit=30)

# Radio buttons for materials
ax_material = plt.axes([0.025, 0.45, 0.22, 0.35])
material_buttons = RadioButtons(ax_material, list(materials.keys()), active=1)

# Animation function
def animate(i):
    global psi, A, B
    psi = np.linalg.solve(A, B @ psi)
    prob_density = np.abs(psi)**2
    line.set_ydata(prob_density)
    return line, V_line

# Update function
def update(val):
    global psi, A, B, V, V0
    new_k0 = k0_slider.val
    selected_material = material_buttons.value_selected
    V, V0 = create_potential(selected_material)
    A, B = crank_nicolson_matrix(V, dx, dt)
    new_psi = gaussian_wavepacket(x, x0, new_k0, sigma)
    new_psi /= np.linalg.norm(new_psi)
    psi[:] = new_psi
    V_line.set_ydata(V / max(1e-10, np.max(V)) * np.max(np.abs(psi)**2))
    energy = compute_energy(new_k0)
    title.set_text(f"Wavepacket Tunneling | Energy ≈ {energy:.2f} eV | Barrier: {V0} eV")
    fig.canvas.draw_idle()

k0_slider.on_changed(update)
speed_slider.on_changed(update)
material_buttons.on_clicked(update)

# Dynamic animation speed control
def update_frame_interval():
    return speed_slider.val

ani = animation.FuncAnimation(fig, animate, frames=Nt, interval=update_frame_interval(), blit=True)
plt.show()
