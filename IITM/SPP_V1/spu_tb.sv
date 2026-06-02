`timescale 1ns / 1ps

module spu_tb;

    // --- 1. Signal Declarations ---
    logic clk;
    logic rst_n;
    logic load_enable;
    logic run_sim;
    
    logic signed [31:0] init_x0, init_x1;
    logic signed [31:0] coeff_A00, coeff_A01, coeff_A10, coeff_A11;
    
    logic signed [31:0] current_x0, current_x1;

    // --- 2. Instantiate Your Physics Engine ---
    spu_core #(
        .DATA_WIDTH(32),
        .FRAC_BITS(16)
    ) uut (
        .clk(clk),
        .rst_n(rst_n),
        .load_enable(load_enable),
        .run_sim(run_sim),
        .init_x0(init_x0),
        .init_x1(init_x1),
        .coeff_A00(coeff_A00),
        .coeff_A01(coeff_A01),
        .coeff_A10(coeff_A10),
        .coeff_A11(coeff_A11),
        .current_x0(current_x0),
        .current_x1(current_x1)
    );

    // --- 3. Generate a 100MHz Clock ---
    always #5 clk = ~clk;

    // --- 4. The Simulation Sequence ---
    initial begin
        // Tell Icarus Verilog to record the waveforms!
        $dumpfile("spu_waveform.vcd");
        $dumpvars(0, spu_tb);

        // Initialize everything to zero
        clk = 0; rst_n = 0; load_enable = 0; run_sim = 0;

        // LOAD THE PYTHON COEFFICIENTS
        coeff_A00 = 32'd65536;
        coeff_A01 = 32'd655;
        coeff_A10 = -32'd25867;
        coeff_A11 = 32'd65208;

        // Initial Position = 10.0 (10 * 65536 = 655360)
        init_x0 = 32'd655360; 
        init_x1 = 32'd0;

        // Release the Reset switch
        #20 rst_n = 1;

        // Pulse the load enable to latch the data into the chip
        #10 load_enable = 1;
        #10 load_enable = 0;

        // Turn on the physics engine loop
        #10 run_sim = 1;

        // Let the simulation run for 30,000 nanoseconds to watch the wave decay
        #30000;
        
        $display("Simulation Complete! Open spu_waveform.vcd in GTKWave.");
        $finish;
    end

endmodule