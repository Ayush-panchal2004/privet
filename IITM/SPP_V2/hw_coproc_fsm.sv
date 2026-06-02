`timescale 1ns / 1ps

module hw_coproc_fsm #(
    parameter DATA_WIDTH = 128,
    parameter ARRAY_SIZE = 4
)(
    input  logic                    aclk,
    input  logic                    aresetn,

    input  logic [DATA_WIDTH-1:0]   s_axis_tdata,
    input  logic                    s_axis_tvalid,
    output logic                    s_axis_tready,
    input  logic                    s_axis_tlast,

    output logic [DATA_WIDTH-1:0]   m_axis_tdata,
    output logic                    m_axis_tvalid,
    input  logic                    m_axis_tready,
    output logic                    m_axis_tlast,

    output logic                    core_enable,
    output logic signed [ARRAY_SIZE-1:0][(DATA_WIDTH/2)/ARRAY_SIZE-1:0] core_data_in,
    output logic signed [ARRAY_SIZE-1:0][(DATA_WIDTH/2)/ARRAY_SIZE-1:0] core_coeff_in,
    
    // Flat 1D vector input
    input  logic [ARRAY_SIZE*ARRAY_SIZE*2*((DATA_WIDTH/2)/ARRAY_SIZE)-1:0] accum_in,

    input  logic                    ctrl_ip_enable,
    input  logic                    ctrl_soft_reset,
    input  logic                    ctrl_auto_trig_en,
    input  logic [15:0]             ctrl_block_size,

    output logic                    status_idle,
    output logic                    status_busy,
    output logic                    status_done,
    output logic [31:0]             beat_count
);

    localparam HALF_WIDTH  = DATA_WIDTH / 2;
    localparam C_ELEM_W    = HALF_WIDTH / ARRAY_SIZE;
    localparam ACCUM_W     = 2 * C_ELEM_W;

    assign s_axis_tready = ctrl_ip_enable;
    assign core_enable   = s_axis_tvalid && ctrl_ip_enable;

    genvar i;
    generate
        for (i = 0; i < ARRAY_SIZE; i++) begin : gen_unpack
            assign core_data_in[i]  = s_axis_tdata[i * C_ELEM_W +: C_ELEM_W];
            assign core_coeff_in[i] = s_axis_tdata[HALF_WIDTH + (i * C_ELEM_W) +: C_ELEM_W];
        end
    endgenerate

    logic [31:0] beat_counter_reg;
    logic        auto_trigger;

    always_ff @(posedge aclk) begin
        if (!aresetn || ctrl_soft_reset) begin
            beat_counter_reg <= 32'd0;
        end else if (s_axis_tvalid && s_axis_tready) begin
            beat_counter_reg <= beat_counter_reg + 1;
        end
    end

    assign beat_count  = beat_counter_reg;
    assign auto_trigger = ctrl_auto_trig_en && s_axis_tvalid && s_axis_tready && (beat_counter_reg == (ctrl_block_size - 1));

    logic manual_trigger;
    assign manual_trigger = !ctrl_auto_trig_en && s_axis_tvalid && s_axis_tready && s_axis_tlast;

    logic capture_trigger;
    assign capture_trigger = auto_trigger || manual_trigger;

    logic signed [ACCUM_W-1:0] shadow_accum [ARRAY_SIZE][ARRAY_SIZE];

    typedef enum logic [1:0] {IDLE, WAIT_LATENCY, SNAPSHOT, TRANSMIT} state_t;
    state_t current_state;
    logic [2:0] serialize_idx;
    logic [3:0] latency_delay_reg;

    always_ff @(posedge aclk) begin
        if (!aresetn || ctrl_soft_reset) begin
            current_state <= IDLE;
            serialize_idx <= '0;
            m_axis_tvalid <= 1'b0;
            m_axis_tlast  <= 1'b0;
            status_done   <= 1'b0;
            latency_delay_reg <= '0;
            for (int r = 0; r < ARRAY_SIZE; r++)
                for (int c = 0; c < ARRAY_SIZE; c++)
                    shadow_accum[r][c] <= '0;
        end else begin
            status_done <= 1'b0; 

            case (current_state)
                IDLE: begin
                    m_axis_tvalid <= 1'b0;
                    m_axis_tlast  <= 1'b0;
                    serialize_idx <= '0;
                    latency_delay_reg <= '0;

                    if (capture_trigger) begin
                        current_state <= WAIT_LATENCY;
                    end
                end

                WAIT_LATENCY: begin
                    latency_delay_reg <= latency_delay_reg + 1;
                    if (latency_delay_reg == (2 * ARRAY_SIZE - 2)) begin
                        current_state <= SNAPSHOT;
                    end
                end

                SNAPSHOT: begin
                    // Flat vector slicing (compatible with Icarus Verilog)
                    for (int r = 0; r < ARRAY_SIZE; r++)
                        for (int c = 0; c < ARRAY_SIZE; c++)
                            shadow_accum[r][c] <= accum_in[(r*ARRAY_SIZE + c)*ACCUM_W +: ACCUM_W];
                    
                    current_state <= TRANSMIT;
                    m_axis_tvalid <= 1'b1;
                end

                TRANSMIT: begin
                    if (m_axis_tready && m_axis_tvalid) begin
                        if (serialize_idx == ARRAY_SIZE - 1) begin
                            current_state <= IDLE;
                            serialize_idx <= '0;
                            m_axis_tvalid <= 1'b0;
                            m_axis_tlast  <= 1'b0;
                            status_done   <= 1'b1; 
                        end else begin
                            serialize_idx <= serialize_idx + 1;
                            m_axis_tlast  <= (serialize_idx + 1 == ARRAY_SIZE - 1);
                        end
                    end
                end
            endcase
        end
    end

    always_comb begin
        m_axis_tdata = '0;
        if (current_state == TRANSMIT) begin
            for (int c = 0; c < ARRAY_SIZE; c++)
                m_axis_tdata[c * ACCUM_W +: ACCUM_W] = shadow_accum[serialize_idx][c];
        end
    end

    assign status_idle = (current_state == IDLE);
    assign status_busy = (current_state == TRANSMIT) || (current_state == SNAPSHOT);

endmodule