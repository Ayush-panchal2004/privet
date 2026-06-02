import numpy as np

# Ask user for number of elements in the state vector (2 for 1-qubit, 4 for 2-qubit, etc.)
n = int(input("Enter number of elements in the quantum state vector (e.g., 2 for 1 qubit): "))

state_vector = []

print("Enter each complex number as two parts (real and imaginary):")

for i in range(n):
    real = float(input(f"Real part of coefficient {i+1}: "))
    imag = float(input(f"Imag part of coefficient {i+1}: "))
    state_vector.append(complex(real, imag))

state_vector = np.array(state_vector)

# Normalize the state
norm = np.vdot(state_vector, state_vector)
state_vector /= np.sqrt(norm)

print(f"\nNormalized state vector:\n{state_vector}")
print(f"Norm of state: {np.vdot(state_vector, state_vector)}")

density_matrix = np.outer(state_vector, np.conjugate(state_vector))
print(f"Density matri ρ:\n {density_matrix}")
rho_square = np.dot(density_matrix, density_matrix)
purity = np.trace(rho_square)
print(f"Purity of the state: {purity}")
if np.isclose(purity, 1):
    print("The state is pure.")
else:
    print("The state is mixed.")
