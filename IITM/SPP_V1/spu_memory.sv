`timescale 1ns / 1ps

// =========================================================================
// Module: spu_memory
// Description: A custom synchronous SRAM block holding the 1,024 physics nodes.
// It stores both x0 (Position) and x1 (Velocity) side-by-side.
// =========================================================================

module spu_memory #(
    parameter DATA_WIDTH = 32,
    parameter MAX_NODES  = 1024,
    parameter ADDR_WIDTH = 10   // 2^10 = 1024
)(
    input  logic                    clk,
    input  logic                    we,         // Write Enable
    input  logic [ADDR_WIDTH-1:0]   addr,       // Address from the FSM
    
    // Data Inputs (From the Math Core's output)
    input  logic signed [DATA_WIDTH-1:0] din_x0,
    input  logic signed [DATA_WIDTH-1:0] din_x1,
    
    // Data Outputs (To the Math Core's input)
    output logic signed [DATA_WIDTH-1:0] dout_x0,
    output logic signed [DATA_WIDTH-1:0] dout_x1
);

    // -------------------------------------------------------------------------
    // The Physical Memory Arrays
    // -------------------------------------------------------------------------
    // We create two separate memory blocks so we can access them simultaneously
    logic signed [DATA_WIDTH-1:0] ram_x0 [0:MAX_NODES-1];
    logic signed [DATA_WIDTH-1:0] ram_x1 [0:MAX_NODES-1];

    // -------------------------------------------------------------------------
    // Synchronous Read/Write Logic
    // -------------------------------------------------------------------------
    always_ff @(posedge clk) begin
        if (we) begin
            // WRITE: Save the new calculated physics state into memory
            ram_x0[addr] <= din_x0;
            ram_x1[addr] <= din_x1;
        end
        // READ: Always output whatever is at the current address
        dout_x0 <= ram_x0[addr];
        dout_x1 <= ram_x1[addr];
    end

endmodule