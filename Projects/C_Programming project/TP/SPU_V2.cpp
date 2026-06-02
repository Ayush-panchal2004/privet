#include <stdio.h>
#include <time.h>
#include <complex.h>

// Compile with: gcc benchmark.c -o benchmark -O3
// Run with: ./benchmark

int main() {
    printf("-------------------------------------------------------------\n");
    printf("CHALLENGER 1: Optimized C Code (CPU)\n");
    printf("Task: 4-Step Unitary Evolution (Complex Float)\n");
    printf("-------------------------------------------------------------\n");

    // 1. SETUP DATA (Standard Quantum States)
    // Psi = 1/sqrt(2) + i/sqrt(2) (Normalized state)
    double complex psi = 0.70710678 + 0.70710678 * I;

    // U = Rotation by small angle (approx 22 degrees)
    // 0.9238 + 0.3826i
    double complex U = 0.92387953 + 0.38268343 * I;

    // 2. START TIMER (Nanosecond Precision)
    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);

    // 3. THE PHYSICS PIPELINE (4 Steps)
    // We force the compiler NOT to optimize this loop away using 'volatile'
    volatile double complex step1 = psi * U;
    volatile double complex step2 = step1 * U;
    volatile double complex step3 = step2 * U;
    volatile double complex psi_final = step3 * U;

    // 4. STOP TIMER
    clock_gettime(CLOCK_MONOTONIC, &end);

    // Calculate duration
    long seconds = end.tv_sec - start.tv_sec;
    long ns = end.tv_nsec - start.tv_nsec;
    if (start.tv_nsec > end.tv_nsec) { // Clock wrap handling
        seconds--;
        ns += 1000000000;
    }
    double total_ns = (double)seconds * 1e9 + (double)ns;

    // 5. PRINT RESULTS
    printf("Input Psi:  %.4f + %.4fi\n", creal(psi), cimag(psi));
    printf("Final Psi:  %.4f + %.4fi\n", creal(psi_final), cimag(psi_final));
    printf("Time Taken: %.2f nanoseconds\n", total_ns);
    printf("-------------------------------------------------------------\n");

    return 0;
}//
// Created by gurup on 1/7/2026.
//
