import time
import cmath

def run_cpu_benchmark():
    print("-------------------------------------------------------------")
    print("CHALLENGER 1: CPU (Python Real-Time)")
    print("Task: 4-Step Unitary Evolution of Wavefunction")
    print("-------------------------------------------------------------")

    # 1. Setup Data (Complex Numbers)
    psi = 100 + 0j      # Initial State
    U = 0 + 1j          # Operator (90 degree rotation)
    
    # 2. Start Timer (Nanosecond precision)
    start_time = time.perf_counter_ns()
    
    # 3. The "Physics" (The exact logic inside your SPU)
    # Step 1
    step1 = psi * U
    # Step 2
    step2 = step1 * U
    # Step 3
    step3 = step2 * U
    # Step 4
    psi_final = step3 * U
    
    # 4. Stop Timer
    end_time = time.perf_counter_ns()
    
    duration_ns = end_time - start_time
    
    print(f"Input Psi:  {psi}")
    print(f"Final Psi:  {psi_final}")
    print(f"CPU Time Taken: {duration_ns} nanoseconds")
    print("-------------------------------------------------------------\n")

if __name__ == "__main__":
    run_cpu_benchmark()