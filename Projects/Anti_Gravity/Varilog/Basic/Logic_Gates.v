// ---------------------------------------------------------
// PART 1: The Hardware Module (The Chip)
// ---------------------------------------------------------
module logic_gates_unit (
    input a,
    input b,
    output out_and,
    output out_or,
    output out_not,
    output out_nand,
    output out_nor,
    output out_xor,
    output out_xnor
);

    // Dataflow Modeling (The Modern Way)
    assign out_and  = a & b;      // AND operator
    assign out_or   = a | b;      // OR operator
    assign out_not  = ~a;         // NOT operator (unary)
    assign out_nand = ~(a & b);   // NAND
    assign out_nor  = ~(a | b);   // NOR
    assign out_xor  = a ^ b;      // XOR (Exclusive OR)
    assign out_xnor = ~(a ^ b);   // XNOR (Exclusive NOR)

endmodule

// ---------------------------------------------------------
// PART 2: The Testbench (The Laboratory)
// ---------------------------------------------------------
module testbench;

    // Inputs are 'reg' because we change them in the testblock
    reg a, b;
    
    // Outputs are 'wire' because the module drives them
    wire out_and, out_or, out_not, out_nand, out_nor, out_xor, out_xnor;

    // Instantiate the Unit Under Test (UUT)
    logic_gates_unit lg (
        .a(a), 
        .b(b), 
        .out_and(out_and), 
        .out_or(out_or), 
        .out_not(out_not), 
        .out_nand(out_nand), 
        .out_nor(out_nor), 
        .out_xor(out_xor), 
        .out_xnor(out_xnor)
    );

    initial begin
        // Print the header for our Truth Table
        $display("---------------------------------------------------------------");
        $display(" A B | AND | OR  | NOT(A) | NAND | NOR | XOR | XNOR");
        $display("---------------------------------------------------------------");
        
        // CORRECTION: Variable names now match the wires declared above
        $monitor(" %b %b |  %b  |  %b  |   %b    |  %b   |  %b  |  %b  |  %b", 
                 a, b, out_and, out_or, out_not, out_nand, out_nor, out_xor, out_xnor);

        // Test Case 1
        a = 0; b = 0;
        #10; // Wait 10 time units

        // Test Case 2
        a = 0; b = 1;
        #10;

        // Test Case 3
        a = 1; b = 0;
        #10;

        // Test Case 4
        a = 1; b = 1;
        #10;

        $finish; // End simulation
    end
endmodule