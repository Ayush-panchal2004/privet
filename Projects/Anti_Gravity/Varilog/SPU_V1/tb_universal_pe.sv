`timescale 1ns / 1ps
import spu_pkg::*; // Import our dictionary

module tb_universal_pe;
    parameter Q = 16; // Fractional bits
    
    // 1. Signals to connect to the "Unit Under Test" (UUT)
    logic clk, rst_n;
    
    // Physics Inputs (Packed Cables)
    complex_t t_north, t_south, t_east, t_west;
    complex_t t_center;
    
    // Physics Rules (Coefficients)
    complex_t t_alpha, t_beta;

    // Output
    complex_t t_next;

    // 2. Instantiate the SPU Cell
    universal_pe #(.Q(Q)) uut (
        .clk(clk), 
        .rst_n(rst_n),
        .i_north(t_north), .i_south(t_south), .i_east(t_east), .i_west(t_west),
        .i_center(t_center),
        .i_alpha(t_alpha), .i_beta(t_beta),
        .o_next(t_next)
    );

    // 3. Clock Generation (Like a heartbeat)
    always #5 clk = ~clk;

    // 4. The Experiment
    initial begin
        $dumpfile("pe_waves.vcd"); // Create waveform file
        $dumpvars(0, tb_universal_pe);
        
        // --- INITIALIZATION ---
        clk = 0; rst_n = 0;
        // Clear all inputs to 0
        t_north = 0; t_south = 0; t_east = 0; t_west = 0;
        t_center = 0; t_alpha = 0; t_beta = 0;

        // Reset the chip
        #20 rst_n = 1;

        $display("-------------------------------------------");
        $display(" SPU Universal Cell Test (Diffusion)");
        $display("-------------------------------------------");

        // --- EXPERIMENT 1: DECAY (The "Leaky Bucket") ---
        // Scenario: Center has 1.0 unit of energy.
        // Rule: Alpha (Self) = 0.9.  Beta (Neighbors) = 0.1.
        // Physics: The cell should shrink to 0.9 because it "loses" energy.
        
        t_center.r = 32'd65536; // 1.0 (in Q16.16)
        t_alpha.r  = 32'd58982; // 0.9 
        t_beta.r   = 32'd6553;  // 0.1
        
        // Wait for the clock to "Tick"
        #10; 
        print_res("Experiment 1: Decay (1.0 -> 0.9)");
        
        
        // --- EXPERIMENT 2: DIFFUSION (The "Incoming Wave") ---
        // Scenario: We are empty (0). North neighbor has 1.0.
        // Rule: Alpha = 0. Beta = 0.5 (We absorb 50% of neighbors).
        // Physics: We should gain 0.5 from North.
        
        t_center = 0; // We are empty
        t_north.r = 32'd65536; // North is full (1.0)
        t_alpha = 0;           // No self-memory
        t_beta.r  = 32'd32768; // 0.5 Flow Rate

        #10;
        print_res("Experiment 2: Flow from North (1.0 * 0.5)");


        // --- EXPERIMENT 3: QUANTUM INTERFERENCE (Complex Numbers) ---
        // Scenario: We are Real(1.0). Neighbor is Imaginary(1.0).
        // Rule: Beta = i (Imaginary rotation).
        // Physics: 1.0i * 1.0i = -1.0. We should see negative real numbers appearing.
        
        t_center = 0;
        t_north.r = 0; t_north.i = 32'd65536; // Neighbor is i
        t_beta.r = 0;  t_beta.i  = 32'd65536; // Beta is i
        
        #10;
        print_res("Experiment 3: Quantum Twist (i * i = -1)");

        $finish;
    end

    // Helper to print results cleanly
    task print_res(input string name);
        $display("[%s]", name);
        $display("  Next State Real: %d", t_next.r); 
        $display("  Next State Imag: %d", t_next.i);
        $display("-------------------------------------------");
    endtask

endmodule