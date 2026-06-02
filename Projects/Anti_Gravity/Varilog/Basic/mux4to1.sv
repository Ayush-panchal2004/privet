/*
    -----------------------------------------------------------------
    MODULE: 4-to-1 Multiplexer (mux4to1)
    
    DESCRIPTION:
    Selects one of four 4-bit inputs based on a 2-bit selector.
    
    DIAGRAM:
               +-------------+
      a[3:0] =>|             |
      b[3:0] =>|   MUX       |
               |   4-to-1    |==> y[3:0]
      c[3:0] =>|             |
      d[3:0] =>|             |
               +------+------+
                      |
                   sel[1:0]
    
    TRUTH TABLE:
    +----------+--------+
    | sel[1:0] | Output |
    +----------+--------+
    |    00    |    a   |
    |    01    |    b   |
    |    10    |    c   |
    |    11    |    d   |
    +----------+--------+
    -----------------------------------------------------------------
*/
module mux4to1(
    input logic [3:0] a,b,c,d,
    input logic [1:0] sel,
    output logic [3:0] y
);

    always_comb begin : mux_4to1_logic
        case(sel)
            2'b00 : y = a;
            2'b01 : y = b;
            2'b10 : y = c;
            2'b11 : y = d;
            default : y = 4'b0;
        endcase
    end

endmodule

module mux4to1_test;
    logic [3:0] a,b,c,d;
    logic [1:0] sel;
    logic [3:0] y;

    mux4to1 dut (
        .a(a),
        .b(b),
        .c(c),
        .d(d),
        .sel(sel),
        .y(y)
    );

    initial begin
        a = 4'b1010;
        b = 4'b0101;
        c = 4'b1100;
        d = 4'b0011;

        sel = 2'b00;
        #10;

        sel = 2'b01;
        #10;

        sel = 2'b10;
        #10;

        sel = 2'b11;
        #10;

        $finish;
    end
    // Monitor block: This block runs in parallel with the stimulus block to log signal changes
    initial begin
        // $monitor is a system task that displays the values of variables whenever any of them changes
        // %0t: Displays the current simulation time ($time) without leading zeros
        // %b: Formats the logic values (sel, a, b, c, d, y) as binary strings
        $monitor("Time: %0t | Select: %b | Inputs: a=%b, b=%b, c=%b, d=%b | Output: y=%b", 
                 $time, sel, a, b, c, d, y);
    end

endmodule
