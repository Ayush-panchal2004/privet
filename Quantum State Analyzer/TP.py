from qiskit import QuantumCircuit, Aer, execute
from qiskit.visualization import plot_state_city, plot_histogram
import matplotlib.pyplot as plt

# Create a quantum circuit with 3 qubits
qc = QuantumCircuit(3)

# Step 1: Prepare |-> on q0
qc.x(0)     # |1>
qc.h(0)     # |-> = (|0> - |1>)/√2

# Step 2: Create entanglement with CNOTs
qc.cx(0, 1)  # q0 -> q1
qc.cx(1, 2)  # q1 -> q2

# Draw circuit
print(qc)
fig1 = qc.draw('mpl')   # this already returns a matplotlib figure
plt.show()

# Simulate statevector
sim = Aer.get_backend('statevector_simulator')
result = execute(qc, sim).result()
statevector = result.get_statevector()
print("\nFinal Statevector:")
print(statevector)

# Plot statevector using matplotlib
fig2 = plot_state_city(statevector)  # returns matplotlib Figure
fig2.suptitle("Statevector (City Plot)")
plt.show()

# Measure to see outcomes
qc.measure_all()
sim2 = Aer.get_backend('qasm_simulator')
result2 = execute(qc, sim2, shots=1024).result()
counts = result2.get_counts()
print("\nMeasurement results:")
print(counts)

# Plot histogram using matplotlib
fig3 = plot_histogram(counts)
fig3.suptitle("Measurement Results")
plt.show()
