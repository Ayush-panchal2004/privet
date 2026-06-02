`timescale 1ns / 1ps

module spu_top_tb;

    parameter MAX_NODES = 1024;
    logic clk, rst_n, start_engine, engine_done;
    logic signed [31:0] coeff_A00, coeff_A01, coeff_A10, coeff_A11;
    
    // Timer variables to calculate physical speed
    integer start_time_ns;
    integer end_time_ns;
    
    spu_top #(
        .DATA_WIDTH(32),
        .FRAC_BITS(16),
        .MAX_NODES(MAX_NODES)
    ) uut (
        .clk(clk),
        .rst_n(rst_n),
        .start_engine(start_engine),
        .coeff_A00(coeff_A00),
        .coeff_A01(coeff_A01),
        .coeff_A10(coeff_A10),
        .coeff_A11(coeff_A11),
        .engine_done(engine_done)
    );

    always #5 clk = ~clk; // 100MHz = 10ns period

    initial begin
        clk = 0; rst_n = 0; start_engine = 0;

        // Load Python Coefficients
        coeff_A00 = 32'd65536;
        coeff_A01 = 32'd655;
        coeff_A10 = -32'd25867;
        coeff_A11 = 32'd65208;

        // Load the Python Data directly into the SRAM!
        $readmemh("init_x0.hex", uut.tank_inst.ram_x0);
        $readmemh("init_x1.hex", uut.tank_inst.ram_x1);

        #50 rst_n = 1;

        $display("--------------------------------------------------");
        $display("HARDWARE SPU BENCHMARK STARTING: 1,024 NODES");
        $display("Clock Speed: 100MHz (10ns per cycle)");
        $display("--------------------------------------------------");

        #20;
        // Mark the start time, flip the switch
        start_time_ns = $time;
        start_engine = 1;
        #10 start_engine = 0; // pulse

        // Wait for the FSM to finish sweeping memory
        wait(engine_done == 1);
        end_time_ns = $time;

        $display("--------------------------------------------------");
        $display("HARDWARE SPU BENCHMARK COMPLETE!");
        $display("Total Simulated Nanoseconds: %0d ns", end_time_ns - start_time_ns);
        $display("Total Clock Cycles: %0d", (end_time_ns - start_time_ns) / 10);
        $display("Physical Frame Processing Time: %0f microseconds!", (end_time_ns - start_time_ns) / 1000.0);
        $display("--------------------------------------------------");

        $finish;
    end
endmodule
