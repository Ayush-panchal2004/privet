# main.py

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import os

# ============================
# 🔹 1. Create plots directory
# ============================
os.makedirs("plots", exist_ok=True)

# ============================
# 🔹 2. Define constants
# ============================
hbar = 1.055e-34        # Reduced Planck constant (J·s)
m = 9.11e-31            # Electron mass (kg)
L = 1e-9                # Well width (1 nm = 1e-9 m)
eV = 1.602e-19          # 1 eV in Joules

# ============================
# 🔹 3. Wavefunction and energy
# ============================
def psi_n(x, n, L=L):
    return np.sqrt(2 / L) * np.sin(n * np.pi * x / L)

def energy_n(n, hbar=hbar, m=m, L=L):
    return (n**2 * np.pi**2 * hbar**2) / (2 * m * L**2)

# ============================
# 🔹 4. Plot ψₙ(x) and |ψₙ(x)|²
# ============================
def plot_wavefunction_and_probability():
    x = np.linspace(0, L, 1000)
    x_nm = x * 1e9  # convert x to nanometers

    plt.figure(figsize=(12, 8))

    # Top: Wavefunctions
    plt.subplot(2, 1, 1)
    for n in range(1, 4):
        plt.plot(x_nm, psi_n(x, n), label=f'n = {n}')
    plt.title("Wavefunctions ψₙ(x) in 1D Infinite Potential Well")
    plt.xlabel("Position x (nm)")
    plt.ylabel("ψₙ(x)")
    plt.legend()
    plt.grid(True)

    # Bottom: Probability densities
    plt.subplot(2, 1, 2)
    for n in range(1, 4):
        plt.plot(x_nm, psi_n(x, n)**2, label=f'n = {n}')
    plt.title("Probability Densities |ψₙ(x)|² in 1D Infinite Potential Well")
    plt.xlabel("Position x (nm)")
    plt.ylabel("|ψₙ(x)|²")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig("plots/wavefunction_and_probability.png")
    plt.show()

# ============================
# 🔹 5. Plot Energy Levels
# ============================
def plot_energy_levels():
    plt.figure(figsize=(10, 6))
    for n in range(1, 6):
        E = energy_n(n) / eV  # Convert to eV
        plt.hlines(E, 0, L * 1e9, colors='b', linestyles='-')
        plt.text(L * 1e9 * 1.05, E, f'{E:.2f} eV', va='center')

    plt.title("Energy Levels of Quantum Particle in 1D Infinite Potential Well")
    plt.xlabel("Position x (nm)")
    plt.ylabel("Energy (eV)")
    plt.xlim(0, L * 1e9 * 1.2)
    plt.ylim(0, energy_n(6) / eV)
    plt.grid(True)
    plt.savefig("plots/energy_levels.png")
    plt.show()

# ============================
# 🔹 6. Time Evolution: ψ(x, t)
# ============================
def psi_xt(x, t, n_states=3):
    psi_total = np.zeros_like(x, dtype=complex)
    for n in range(1, n_states + 1):
        En = energy_n(n)
        wn = En / hbar
        psi_nx = psi_n(x, n)
        phase = np.exp(-1j * wn * t)
        psi_total += (1 / n_states) * psi_nx * phase
    return psi_total

def animate_wavefunction():
    x = np.linspace(0, L, 1000)
    fig, ax = plt.subplots()
    line, = ax.plot([], [], lw=2)
    ax.set_xlim(0, L)
    ax.set_ylim(0, 3e18)
    ax.set_title("Time Evolution of |Ψ(x, t)|²")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("|Ψ(x, t)|²")

    def init():
        line.set_data([], [])
        return line,

    def update(frame):
        t = frame * 1e-17
        psi = psi_xt(x, t)
        prob_density = np.abs(psi) ** 2
        line.set_data(x, prob_density)
        return line,

    ani = animation.FuncAnimation(fig, update, frames=300, init_func=init,
                                  blit=True, interval=50)
    plt.show()

# ============================
# 🔹 7. Main Driver Code
# ============================
if __name__ == "__main__":
    plot_wavefunction_and_probability()
    plot_energy_levels()
    animate_wavefunction()
