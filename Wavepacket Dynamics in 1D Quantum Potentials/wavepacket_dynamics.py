import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.linalg import expm  # for stable time evolution

# Constants (using natural units: ℏ = 1, m = 1)
hbar = 1.0
m = 1.0

# Spatial grid
x_min, x_max, N = -20, 20, 2048
x = np.linspace(x_min, x_max, N)
dx = x[1] - x[0]

# Time setup
dt = 0.001
steps = 2000

# Initial Gaussian wavepacket parameters
x0 = -10       # initial position
k0 = 15         # momentum
sigma = 0.8    # width

# Initial wavefunction ψ(x, 0)
psi = (1 / (sigma * np.pi**0.25)) * np.exp(-(x - x0)**2 / (2 * sigma**2)) * np.exp(1j * k0 * x)
psi /= np.sqrt(np.sum(np.abs(psi)**2) * dx)  # normalize

# Define potential V(x)
V = np.zeros(N)

# Example: finite potential barrier in the middle
barrier_width = 1000
barrier_height = 200
center = N // 2
V[center - barrier_width//2 : center + barrier_width//2] = barrier_height

# Discrete Laplacian operator (second derivative matrix)
laplacian = (-2 * np.eye(N) + np.eye(N, k=1) + np.eye(N, k=-1)) / dx**2

# Hamiltonian matrix: H = -ħ²/2m ∇² + V(x)
H = - (hbar**2 / (2 * m)) * laplacian + np.diag(V)

# Time evolution operator using matrix exponential (unitary & stable)
U = expm(-1j * H * dt / hbar)

# Set up plot
fig, ax = plt.subplots(figsize=(10, 6))
line, = ax.plot(x, np.abs(psi)**2, color='blue', label='|ψ(x, t)|²')
ax.plot(x, V / np.max(V) * 1.5, color='red', linestyle='--', label='V(x) (scaled)')  # scaled potential
ax.set_xlim(x_min, x_max)
ax.set_ylim(0, 2.0)
ax.set_xlabel("x", fontsize=12)
ax.set_ylabel("Probability Density", fontsize=12)
ax.set_title("Quantum Wavepacket Time Evolution", fontsize=14)
ax.legend()

# Update function for animation
def update(frame):
    global psi
    psi = U @ psi
    prob_density = np.abs(psi)**2
    line.set_ydata(prob_density)
    return line,

# Animate
ani = animation.FuncAnimation(fig, update, frames=steps, interval=1, blit=True)
plt.tight_layout()
plt.show()
