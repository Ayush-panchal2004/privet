`timescale 1ns / 1ps

module tb_qmult;

    // 1. Signals to connect to the chip
    parameter N = 32;
    parameter Q = 16;
    
    logic signed [N-1:0] t_a;
    logic signed [N-1:0] t_b;
    wire  signed [N-1:0] t_res;
    wire                 t_ovr;

    // 2. Instantiate the Unit Under Test (UUT)
    qmult #(
        .Q(Q),
        .N(N)
    ) uut (
        .i_a(t_a),
        .i_b(t_b),
        .o_res(t_res),
        .o_ovr(t_ovr)
    );

    // 3. The Testing Logic
    initial begin
        $dumpfile("qmult_waves.vcd"); // Create a waveform file
        $dumpvars(0, tb_qmult);

        $display("---------------------------------------------------");
        $display(" SPU Fixed-Point Multiplier Test");
        $display(" Q16.16 Format: 1.0 = 65536 (1 << 16)");
        $display("---------------------------------------------------");

        // TEST CASE 1: 1.0 * 1.0 = 1.0
        t_a = 32'd65536; 
        t_b = 32'd65536;
        #10; 
        print_result("1.0 * 1.0");

        // TEST CASE 2: 0.5 * 0.5 = 0.25
        t_a = 32'd32768; 
        t_b = 32'd32768;
        #10;
        print_result("0.5 * 0.5");

        // TEST CASE 3: Negative Numbers (-2.0 * 1.5 = -3.0)
        t_a = -32'd131072;
        t_b = 32'd98304;
        #10;
        print_result("-2.0 * 1.5");

        // TEST CASE 4: Small Physics Number (0.01 * 0.01)
        t_a = 32'd655;
        t_b = 32'd655;
        #10;
        print_result("0.01 * 0.01");

        $display("---------------------------------------------------");
        $finish; 
    end

    // Helper task to print results nicely
    task print_result(input string name);
        begin
            $display("Test: %s", name);
            $display("  Input A: %d", t_a);
            $display("  Input B: %d", t_b);
            $display("  Result : %d  (Expected approx: InputA * InputB / 65536)", t_res);
            $display("---------------------------------------------------");
        end
    endtask

endmodule