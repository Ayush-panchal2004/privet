`timescale 1ns / 1ps

module hw_coproc_systolic_core #(
    parameter DATA_WIDTH = 16,
    parameter ARRAY_SIZE = 4
)(
    input  logic                                  aclk,
    input  logic                                  aresetn,
    input  logic                                  enable,
    
    input  logic signed [ARRAY_SIZE-1:0][DATA_WIDTH-1:0] data_in,
    input  logic signed [ARRAY_SIZE-1:0][DATA_WIDTH-1:0] coeff_in,
    
    // Flat 1D vector for universal compatibility
    output logic [ARRAY_SIZE*ARRAY_SIZE*(2*DATA_WIDTH)-1:0] accum_out
);

    // Internal unpacked array for Icarus Verilog compatibility
    logic signed [2*DATA_WIDTH-1:0] accum_internal [ARRAY_SIZE][ARRAY_SIZE];
    
    logic signed [ARRAY_SIZE-1:0][ARRAY_SIZE-1:0][DATA_WIDTH-1:0] data_pipe;
    logic signed [ARRAY_SIZE-1:0][ARRAY_SIZE-1:0][DATA_WIDTH-1:0] coeff_pipe;

    genvar i, j;
    generate
        for (i = 0; i < ARRAY_SIZE; i++) begin : gen_mac_row
            for (j = 0; j < ARRAY_SIZE; j++) begin : gen_mac_col
                
                wire signed [DATA_WIDTH-1:0] cur_data;
                wire signed [DATA_WIDTH-1:0] cur_coeff;
                
                if (j == 0) begin : gen_data_in_edge
                    assign cur_data = data_in[i];
                end else begin : gen_data_pipe
                    assign cur_data = data_pipe[i][j-1];
                end
                
                if (i == 0) begin : gen_coeff_in_edge
                    assign cur_coeff = coeff_in[j];
                end else begin : gen_coeff_pipe
                    assign cur_coeff = coeff_pipe[i-1][j];
                end

                always_ff @(posedge aclk) begin
                    if (!aresetn) begin
                        accum_internal[i][j] <= '0;
                        data_pipe[i][j]  <= '0;
                        coeff_pipe[i][j] <= '0;
                    end 
                    else if (enable) begin
                        accum_internal[i][j] <= accum_internal[i][j] + (cur_data * cur_coeff);
                        data_pipe[i][j] <= cur_data;
                        coeff_pipe[i][j] <= cur_coeff;
                    end
                end
            end
        end
    endgenerate

    // Pack the internal array into the 1D output vector
    genvar r, c;
    generate
        for (r = 0; r < ARRAY_SIZE; r++) begin : gen_out_r
            for (c = 0; c < ARRAY_SIZE; c++) begin : gen_out_c
                assign accum_out[(r*ARRAY_SIZE + c)*(2*DATA_WIDTH) +: (2*DATA_WIDTH)] = accum_internal[r][c];
            end
        end
    endgenerate

endmodule