#ifndef SIMULATOR_H
#define SIMULATOR_H

#include <complex.h>
#include <stdint.h>

#define NUM_QUBITS 10
#define STATE_VECTOR_SIZE (1 << NUM_QUBITS)

typedef struct {
    double complex state[STATE_VECTOR_SIZE];
} QuantumState;

// --- Initialization ---
void init_state(QuantumState *qs);

// --- Apply Single-Qubit Gate ---
void apply_single_qubit_gate(QuantumState *qs, double complex gate[2][2], int target_qubit);

// --- Apply Controlled Gate (control → target) ---
void apply_controlled_gate(QuantumState *qs, double complex gate[2][2], int control_qubit, int target_qubit);

// --- Apply Toffoli (CCX: two controls, one target) ---
void apply_toffoli_gate(QuantumState *qs, int control1, int control2, int target);

// --- Normalize ---
void normalize_state(QuantumState *qs);

// --- Print Top-N Amplitudes (for debugging) ---
void print_top_states(const QuantumState *qs, int top_n);

#endif
