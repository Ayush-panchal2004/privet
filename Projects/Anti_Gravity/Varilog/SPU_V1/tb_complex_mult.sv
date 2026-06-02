`timescale 1ns / 1ps
import spu_pkg::*; // Import the dictionary

module tb_complex_mult;
    parameter Q = 16;

    // 1. Declare signals using the new Structure
    complex_t t_a;
    complex_t t_b;
    complex_t t_res;

    // 2. Instantiate the Unit
    complex_mult #(.Q(Q)) uut (
        .i_a(t_a),
        .i_b(t_b),
        .o_res(t_res)
    );

    initial begin
        $dumpfile("complex_waves.vcd");
        $dumpvars(0, tb_complex_mult);
        
        $display("-------------------------------------------");
        $display(" SPU Complex Multiplier Test (Packed)");
        $display("-------------------------------------------");

        // TEST 1: (1 + 1i) * (1 + 1i)
        // We pack the numbers into the struct using .r and .i
        t_a.r = 32'd65536; t_a.i = 32'd65536; // 1.0 + 1.0i
        t_b.r = 32'd65536; t_b.i = 32'd65536; // 1.0 + 1.0i
        #10;
        print_res("Square(1+i) -> Should be 0 + 2i");

        // TEST 2: i * i = -1
        t_a.r = 0;         t_a.i = 32'd65536; // 0 + 1.0i
        t_b.r = 0;         t_b.i = 32'd65536; // 0 + 1.0i
        #10;
        print_res("i * i -> Should be -1 + 0i");

        $finish;
    end

    task print_res(input string name);
        $display("[%s]", name);
        $display("  Result Real: %d", t_res.r); 
        $display("  Result Imag: %d", t_res.i);
        $display("-------------------------------------------");
    endtask
endmodule