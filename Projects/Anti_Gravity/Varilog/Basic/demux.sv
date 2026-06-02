/*
    -----------------------------------------------------------------
    MODULE: 1-to-4 Demultiplexer (demux1to4)
    
    DESCRIPTION:
    Routes a single 1-bit input (d) to one of four outputs (y)
    based on a 2-bit selector (sel).
    
    DIAGRAM:
                     +-------------+
                     |             |= y[0] (if sel=00)
       Data In (d) ==|   DEMUX     |= y[1] (if sel=01)
                     |   1-to-4    |= y[2] (if sel=10)
                     |             |= y[3] (if sel=11)
                     +------+------+
                            |
                         sel[1:0]
    
    TRUTH TABLE:
    +-----+----------+-------------------------+
    |  d  | sel[1:0] | y[3] y[2] y[1] y[0]     |
    +-----+----------+-------------------------+
    |  0  |    XX    |  0    0    0    0       | (If Data is 0, output is 0)
    |  1  |    00    |  0    0    0    1       |
    |  1  |    01    |  0    0    1    0       |
    |  1  |    10    |  0    1    0    0       |
    |  1  |    11    |  1    0    0    0       |
    +-----+----------+-------------------------+
    -----------------------------------------------------------------
*/

module demux1to4 (
    input  logic       d,   // The single Data Input
    input  logic [1:0] sel, // The Selector
    output logic [3:0] y    // The 4 Outputs (bundled as a bus)
);

    always_comb begin
        // CRITICAL STEP: Default Assignment
        // We set ALL outputs to 0 immediately. 
        // Later, the case statement will overwrite just ONE of them.
        // If you skip this line, you create "Latches" (accidental memory).
        y = 4'b0000;

        case (sel)
            2'b00: y[0] = d;  // Route d to the 0th wire
            2'b01: y[1] = d;  // Route d to the 1st wire
            2'b10: y[2] = d;  // Route d to the 2nd wire
            2'b11: y[3] = d;  // Route d to the 3rd wire
            default: y = 4'b0000; // Safety net
        endcase
    end

endmodule

module demux1to4_test;

    // 1. Declare signals
    logic       d;
    logic [1:0] sel;
    logic [3:0] y;

    // 2. Instantiate the DUT (Device Under Test)
    demux1to4 dut (
        .d(d),
        .sel(sel),
        .y(y)
    );

    // 3. Stimulus Block
    initial begin
        // Set up the waveform dumping for GTKWave
        $dumpfile("demux_waves.vcd");
        $dumpvars;

        // Start with Data = 1 (so we can see it move)
        d = 1;
        
        // Cycle through all selectors
        $display("-------------------------------------------");
        $display("Testing DEMUX with Input Data = 1");
        $display("-------------------------------------------");
        
        sel = 2'b00; #10;
        sel = 2'b01; #10;
        sel = 2'b10; #10;
        sel = 2'b11; #10;

        // Test with Data = 0 (Output should stay 0)
        $display("Testing DEMUX with Input Data = 0");
        d = 0;
        sel = 2'b00; #10;

        $display("-------------------------------------------");
        $finish;
    end

    // 4. Monitor Block (Prints results to terminal)
    initial begin
        $monitor("Time: %0t | Data In: %b | Sel: %b | Output Bus (y3 y2 y1 y0): %b", 
                 $time, d, sel, y);
    end

endmodule