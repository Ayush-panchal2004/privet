import numpy as np
import matplotlib.pyplot as plt
from qiskit.quantum_info import SparsePauliOp, Statevector
from qiskit.circuit import QuantumCircuit
from qiskit.circuit.library import PauliEvolutionGate

def build_hamiltonian(num_qubits):
    """
    Generates a synthetic Hamiltonian matrix for a Carbon-12 nucleus + Proton system.
    """
    dim = 2**num_qubits
    matrix = np.zeros((dim, dim), dtype=complex)
    
    # Diagonal Elements (Energies in MeV)
    matrix[0, 0] = 0.0      # Ground State
    matrix[1, 1] = 4.44     # Excited State
    matrix[2, 2] = 15.0     # Absorbed State
    
    # Random high energies for other states
    np.random.seed(42) # Ensure reproducibility
    for i in range(3, dim):
        matrix[i, i] = np.random.uniform(20.0, 50.0)
        
    # Off-Diagonal Elements (Coupling)
    coupling_constant = 2.5
    matrix[0, 2] = coupling_constant
    matrix[2, 0] = coupling_constant
    
    return matrix

def run_simulation():
    print("Initializing Carbon-12 Scattering Simulation...")
    
    # Parameters
    num_qubits = 4
    dt = 0.1  # Time step in fs
    steps = 50
    
    # 1. Physics Model
    H_matrix = build_hamiltonian(num_qubits)
    
    # 2. Quantum Encoding
    # Convert Numpy matrix to Qiskit SparsePauliOp
    # This decomposes the Hamiltonian into Pauli strings (I, X, Y, Z)
    hamiltonian_op = SparsePauliOp.from_operator(H_matrix)
    
    # 3. Simulation Engine
    times = []
    survival_probs = []
    
    # Initialize in Ground State |0...0> (Index 0)
    # We use Statevector for exact simulation as permitted
    current_state = Statevector.from_label('0' * num_qubits)
    
    # Create the time evolution gate for one step: U(dt) = e^{-i H dt}
    evolution_gate = PauliEvolutionGate(hamiltonian_op, time=dt)
    
    print(f"Running {steps} time steps...")
    
    for step in range(steps + 1):
        t = step * dt
        times.append(t)
        
        # Calculate Survival Probability: P(t) = |<0|psi(t)>|^2
        # Since we start at |0>, this is simply the probability of measuring the '0' state
        probs = current_state.probabilities()
        survival_prob = probs[0]
        survival_probs.append(survival_prob)
        
        # Evolve the state for the next step
        # We append the evolution gate to a temporary circuit and evolve the statevector
        qc = QuantumCircuit(num_qubits)
        qc.append(evolution_gate, range(num_qubits))
        current_state = current_state.evolve(qc)
        
    print("Simulation Complete")
    
    # 4. Visualization
    plt.figure(figsize=(10, 6))
    plt.plot(times, survival_probs, color='b', marker='o', markersize=4, linestyle='-', linewidth=1.5, label='Ground State Survival P(t)')
    plt.title('Real-Time Quantum Simulation of Carbon-12 Scattering')
    plt.xlabel('Time (fs)')
    plt.ylabel('Survival Probability P(t)')
    plt.ylim(-0.05, 1.05)
    plt.grid(True, which='both', linestyle='--', alpha=0.7)
    plt.legend()
    
    output_filename = 'carbon_scattering_simulation.png'
    plt.savefig(output_filename, dpi=300)
    print(f"Plot saved to {output_filename}")

if __name__ == "__main__":
    run_simulation()
