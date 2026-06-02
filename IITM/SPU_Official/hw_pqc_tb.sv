`timescale 1ns / 1ps

module hw_pqc_tb;
    parameter AXI_DATA_WIDTH = 128;
    parameter CLK_PERIOD = 10; // 100 MHz -> 10ns period

    logic aclk;
    logic aresetn;

    logic [AXI_DATA_WIDTH-1:0] s_axis_tdata;
    logic s_axis_tvalid;
    logic s_axis_tready;
    logic s_axis_tlast;

    logic [AXI_DATA_WIDTH-1:0] m_axis_tdata;
    logic m_axis_tvalid;
    logic m_axis_tready;
    logic m_axis_tlast;

    // Instantiate Top
    hw_pqc_top dut (
        .aclk(aclk),
        .aresetn(aresetn),
        .s_axis_tdata(s_axis_tdata),
        .s_axis_tvalid(s_axis_tvalid),
        .s_axis_tready(s_axis_tready),
        .s_axis_tlast(s_axis_tlast),
        .m_axis_tdata(m_axis_tdata),
        .m_axis_tvalid(m_axis_tvalid),
        .m_axis_tready(m_axis_tready),
        .m_axis_tlast(m_axis_tlast)
    );

    // Clock generation
    initial begin
        aclk = 0;
        forever #(CLK_PERIOD/2) aclk = ~aclk;
    end

    // Memory arrays for file I/O
    logic [AXI_DATA_WIDTH-1:0] stimulus_mem [0:63]; // 64 chunks of 128-bits for 256 coefficients
    integer cycle_count;
    integer start_time_cycles;
    integer end_time_cycles;

    initial begin
        $dumpfile("pqc_sim.vcd");
        $dumpvars(0, hw_pqc_tb);

        // Load the Python-generated AXI-Stream test vectors
        $readmemh("axi_stream_pqc_input.hex", stimulus_mem);

        aresetn = 0;
        s_axis_tvalid = 0;
        s_axis_tdata = 0;
        s_axis_tlast = 0;
        m_axis_tready = 1;
        cycle_count = 0;

        #(CLK_PERIOD * 5);
        aresetn = 1;
        #(CLK_PERIOD * 5);

        $display("[SIM] Starting AXI Stream Injection...");
        start_time_cycles = cycle_count;

        // Stream 64 beats of AXI data
        for (int i = 0; i < 64; i++) begin
            @(posedge aclk);
            s_axis_tvalid <= 1;
            s_axis_tdata <= stimulus_mem[i];
            s_axis_tlast <= (i == 63) ? 1 : 0;
            
            // Wait if the core says it's not ready
            if (!s_axis_tready) begin
                wait (s_axis_tready);
            end
        end

        @(posedge aclk);
        s_axis_tvalid <= 0;
        s_axis_tlast <= 0;
    end
    
    // Cycle counter for performance benchmarking
    always @(posedge aclk) begin
        cycle_count <= cycle_count + 1;
    end

    // Output capture
    integer out_idx = 0;
    integer fd;
    
    initial begin
        fd = $fopen("hardware_pqc_results.txt", "w");
        forever begin
            @(posedge aclk);
            if (m_axis_tvalid && m_axis_tready) begin
                // Extract 4 16-bit values from lower 64 bits and write to file
                $fdisplay(fd, "%0d", $signed(m_axis_tdata[15:0]));
                $fdisplay(fd, "%0d", $signed(m_axis_tdata[31:16]));
                $fdisplay(fd, "%0d", $signed(m_axis_tdata[47:32]));
                $fdisplay(fd, "%0d", $signed(m_axis_tdata[63:48]));
                out_idx += 4;
                if (out_idx == 256) begin
                    end_time_cycles = cycle_count;
                    $display("[SIM] AXI Stream Output Complete.");
                    $display("[BENCHMARK] Hardware Execution: %0d clock cycles", end_time_cycles - start_time_cycles);
                    $display("[BENCHMARK] Latency at 100MHz: %0.2f microseconds", (end_time_cycles - start_time_cycles) * 0.01);
                    $fclose(fd);
                    $finish;
                end
            end
        end
    end

    // Safety Timeout
    initial begin
        #(CLK_PERIOD * 1000);
        $display("[ERROR] Simulation Timeout. AXI Deadlock detected.");
        $finish;
    end
endmodule
