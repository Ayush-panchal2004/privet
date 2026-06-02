`timescale 1ns / 1ps

// =============================================================================
// Module:      hw_pqc_ntt_butterfly
// Description: Cooley-Tukey Butterfly Unit for ML-KEM NTT
//              3-Stage Pipelined ASIC Datapath (Barrett Reduction)
// =============================================================================

module hw_pqc_ntt_butterfly #(
    parameter int Q = 3329,
    parameter int BARRETT_M = 20159,
    parameter int BARRETT_K = 26
) (
    input  logic               aclk,
    input  logic               aresetn,
    input  logic               enable,
    
    input  logic signed [15:0] a_in,
    input  logic signed [15:0] b_in,
    input  logic signed [15:0] twiddle_in,
    
    output logic signed [15:0] a_out,
    output logic signed [15:0] b_out
);

    // =========================================================================
    // STAGE 1: MULTIPLICATION
    // =========================================================================
    logic signed [15:0] a_reg1;
    logic signed [31:0] x_reg1; // Product of B * Twiddle

    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            a_reg1 <= '0;
            x_reg1 <= '0;
        end else if (enable) begin
            a_reg1 <= a_in;
            x_reg1 <= b_in * twiddle_in;
        end
    end

    // =========================================================================
    // STAGE 2: BARRETT QUOTIENT ESTIMATION
    // =========================================================================
    logic signed [15:0] a_reg2;
    logic signed [31:0] x_reg2;
    logic signed [15:0] q1_reg2;
    
    logic signed [47:0] q1_calc;

    always_comb begin
        // Cast to 48-bit to prevent overflow during Barrett constant multiplication
        q1_calc = (48'(x_reg1) * BARRETT_M) + (1 << (BARRETT_K - 1));
    end

    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            a_reg2  <= '0;
            x_reg2  <= '0;
            q1_reg2 <= '0;
        end else if (enable) begin
            a_reg2  <= a_reg1;
            x_reg2  <= x_reg1;
            q1_reg2 <= q1_calc >>> BARRETT_K;
        end
    end

    // =========================================================================
    // STAGE 3: BARRETT SUBTRACTION & ACCUMULATION
    // =========================================================================
    logic signed [31:0] r_temp;
    logic signed [15:0] v_val;
    logic signed [16:0] a_temp;
    logic signed [16:0] b_temp;
    logic signed [15:0] a_next;
    logic signed [15:0] b_next;

    always_comb begin
        // 1. Barrett Remainder (x - q * Q)
        // Multiplying by Q is cheap in ASIC (shifts and adds)
        r_temp = x_reg2 - (q1_reg2 * Q);
        
        // Adjust bounds (Force to [0, Q-1])
        if (r_temp < 0) begin
            v_val = r_temp[15:0] + Q;
        end else if (r_temp >= Q) begin
            v_val = r_temp[15:0] - Q;
        end else begin
            v_val = r_temp[15:0];
        end

        // 2. Butterfly Addition/Subtraction
        a_temp = a_reg2 + v_val;
        b_temp = a_reg2 - v_val;

        // 3. Modulo wrap for output
        a_next = (a_temp >= Q) ? (a_temp[15:0] - Q[15:0]) : a_temp[15:0];
        b_next = (b_temp < 0)  ? (b_temp[15:0] + Q[15:0]) : b_temp[15:0];
    end

    always_ff @(posedge aclk) begin
        if (!aresetn) begin
            a_out <= '0;
            b_out <= '0;
        end else if (enable) begin
            a_out <= a_next;
            b_out <= b_next;
        end
    end

endmodule
