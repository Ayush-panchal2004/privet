import numpy as np
from numpy import sqrt, log2
import matplotlib.pyplot as plt

# ------------------------------------
# Normalize a custom state vector
# ------------------------------------
def normalize(state):
    norm = np.linalg.norm(state)
    return np.array(state) / norm

# ------------------------------------
# Build density matrix ρ = |ψ⟩⟨ψ|
# ------------------------------------
def density_matrix(state):
    ket = state.reshape((-1, 1))
    bra = np.conjugate(state.reshape((1, -1)))
    return ket @ bra

# ------------------------------------
# Check if a state is pure or mixed
# ------------------------------------
def is_pure(rho):
    trace_rho_squared = np.trace(rho @ rho)
    return np.isclose(trace_rho_squared, 1)

# ------------------------------------
# Von Neumann entropy
# ------------------------------------
def entropy(rho):
    eigvals = np.linalg.eigvalsh(rho)
    eigvals = eigvals[eigvals > 1e-10]  # remove zero or near-zero
    return -np.sum(eigvals * np.log2(eigvals))

# ------------------------------------
# Partial trace over second qubit (Sujal)
# ------------------------------------
def partial_trace_qubit_b(rho):
    reduced = np.zeros((2, 2), dtype=complex)
    reduced[0, 0] = rho[0, 0] + rho[1, 1]
    reduced[0, 1] = rho[0, 2] + rho[1, 3]
    reduced[1, 0] = rho[2, 0] + rho[3, 1]
    reduced[1, 1] = rho[2, 2] + rho[3, 3]
    return reduced

# ------------------------------------
# Plot density matrix
# ------------------------------------
def plot_density_matrix(rho, title="Density Matrix"):
    plt.imshow(np.abs(rho), cmap='viridis')
    plt.colorbar()
    plt.title(title)
    plt.xlabel("Column")
    plt.ylabel("Row")
    plt.show()

# ------------------------------------
# Main Program
# ------------------------------------
if __name__ == "__main__":
    print("🔬 Quantum State Analyzer")
    print("Enter a 4-dimensional state vector (e.g. 2, sqrt(5), sqrt(6), sqrt(15)):")

    user_input = input("→ Enter values separated by commas: ")
    raw_state = [eval(x.strip()) for x in user_input.split(",")]
    state = normalize(np.array(raw_state, dtype=complex))

    print("\n✅ Normalized state vector:")
    print(state)

    rho = density_matrix(state)
    print("\n📐 Density matrix ρ:")
    print(np.round(rho, 3))

    print("\n🔍 Checking if state is pure or mixed...")
    if is_pure(rho):
        print("→ State is PURE.")
    else:
        print("→ State is MIXED.")

    S = entropy(rho)
    print(f"\n🧠 Von Neumann Entropy: S(ρ) = {S:.4f} bits")

    print("\n🔄 Computing reduced density matrix for Ayush (tracing out Sujal)...")
    rho_A = partial_trace_qubit_b(rho)
    print(np.round(rho_A, 3))

    try:
        plot_density_matrix(rho, "Full Density Matrix")
        plot_density_matrix(rho_A, "Reduced Matrix (Ayush)")
    except:
        print("Matplotlib not available or plotting error.")
