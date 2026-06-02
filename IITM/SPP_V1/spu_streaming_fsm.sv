`timescale 1ns / 1ps

// =========================================================================
// Module: spu_streaming_fsm
// Description: The "Driver" that time-multiplexes the math core. 
// It reads physics nodes from SRAM, feeds the core, waits for the math, 
// and writes the result back to SRAM.
// =========================================================================

module spu_streaming_fsm #(
    parameter MAX_NODES = 1024 // How many physics nodes we are simulating
)(
    input  logic        clk,
    input  logic        rst_n,
    input  logic        start_engine,  // The trigger signal from the main CPU
    
    // --- Connections to our SPU Core ---
    output logic        core_load_enable,
    output logic        core_run_sim,
    
    // --- Connections to the SRAM (Memory) ---
    output logic [15:0] mem_addr,
    output logic        mem_read_en,
    output logic        mem_write_en,
    
    // --- Status ---
    output logic        engine_done
);

    // -------------------------------------------------------------------------
    // State Machine Declarations
    // -------------------------------------------------------------------------
    typedef enum logic [2:0] {
        ST_IDLE      = 3'd0,
        ST_FETCH     = 3'd1, // Grab data from memory
        ST_LOAD      = 3'd2, // Push data into the math core
        ST_COMPUTE   = 3'd3, // Wait for the 3-cycle pipeline
        ST_WRITEBACK = 3'd4  // Save the answer back to memory
    } state_t;

    state_t current_state, next_state;
    
    // Counters
    logic [15:0] node_counter;
    logic [1:0]  wait_cycles;

    // -------------------------------------------------------------------------
    // FSM Sequential Logic (State Memory)
    // -------------------------------------------------------------------------
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            current_state <= ST_IDLE;
            node_counter  <= '0;
            wait_cycles   <= '0;
        end else begin
            current_state <= next_state;
            
            // Manage the node counter sweeping across memory
            if (current_state == ST_WRITEBACK) begin
                node_counter <= node_counter + 1'b1;
            end else if (current_state == ST_IDLE) begin
                node_counter <= '0;
            end

            // Manage the wait cycles for the compute pipeline
            if (current_state == ST_COMPUTE) begin
                wait_cycles <= wait_cycles + 1'b1;
            end else begin
                wait_cycles <= '0;
            end
        end
    end

    // -------------------------------------------------------------------------
    // FSM Combinational Logic (Next State & Outputs)
    // -------------------------------------------------------------------------
    always_comb begin
        // Default outputs (Keep everything quiet)
        next_state       = current_state;
        core_load_enable = 1'b0;
        core_run_sim     = 1'b0;
        mem_read_en      = 1'b0;
        mem_write_en     = 1'b0;
        engine_done      = 1'b0;
        mem_addr         = node_counter;

        case (current_state)
            ST_IDLE: begin
                engine_done = 1'b1; // Tell the CPU we are ready
                if (start_engine) begin
                    next_state = ST_FETCH;
                end
            end

            ST_FETCH: begin
                mem_read_en = 1'b1; // Ask SRAM for the numbers
                next_state  = ST_LOAD;
            end

            ST_LOAD: begin
                core_load_enable = 1'b1; // Latch numbers into the SPU core
                next_state       = ST_COMPUTE;
            end

            ST_COMPUTE: begin
                core_run_sim = 1'b1; // Turn the math engine ON
                // Wait for your 3-cycle pipeline to finish the math
                if (wait_cycles == 2'd2) begin
                    next_state = ST_WRITEBACK;
                end
            end

            ST_WRITEBACK: begin
                mem_write_en = 1'b1; // Save the newly calculated state to SRAM
                
                // Check if we processed all 1,024 nodes
                if (node_counter == MAX_NODES - 1) begin
                    next_state = ST_IDLE; // We are done!
                end else begin
                    next_state = ST_FETCH; // Loop back for the next node
                end
            end
            
            default: next_state = ST_IDLE;
        endcase
    end

endmodule