# SPU Core Pipeline Architecture

This document contains the structural dataflow and pipeline blueprint for the Spacial Processing Unit (SPU).
You can view this diagram directly on GitHub, or install a Markdown Preview extension in VS Code with Mermaid support.

```mermaid
flowchart TD
    %% Styling
    classDef io fill:#f9f,stroke:#333,stroke-width:2px;
    classDef core fill:#eef,stroke:#333,stroke-width:2px;
    classDef row fill:#ffe,stroke:#333,stroke-width:2px;
    classDef mac fill:#dfd,stroke:#333,stroke-width:2px;

    %% External Inputs
    init_state(["Initial State Vectors (x0, x1)"]) ::: io
    coeff_mat(["Programmed Physics Matrix A"]) ::: io
    
    subgraph SP_CORE [spu_core.sv : Hardware Feedback Engine]
        direction TB
        
        MUX{Load or Loop?}
        REG["State Registers <br/> (state_x0_reg, state_x1_reg)"]
        CTRL{{"3-Cycle Pipeline Catcher <br/> (pipe_cnt == 2)"}}

        subgraph ROW0 [spu_row_compute.sv : Computes new x0]
            direction LR
            MAC00("spu_mac_cell <br/> (A00 * x0)") ::: mac
            MAC01("spu_mac_cell <br/> (A01 * x1)") ::: mac
            ADD0(("Stage 3 <br/> (+)"))
            MAC00 --> ADD0
            MAC01 --> ADD0
        end

        subgraph ROW1 [spu_row_compute.sv : Computes new x1]
            direction LR
            MAC10("spu_mac_cell <br/> (A10 * x0)") ::: mac
            MAC11("spu_mac_cell <br/> (A11 * x1)") ::: mac
            ADD1(("Stage 3 <br/> (+)"))
            MAC10 --> ADD1
            MAC11 --> ADD1
        end
    end

    %% Logic Flow
    init_state -->|load_enable| MUX
    MUX --> REG
    REG -->|Current x0, x1| ROW0
    REG -->|Current x0, x1| ROW1
    
    coeff_mat --> ROW0
    coeff_mat --> ROW1
    
    ADD0 -->|next_x0_wire| CTRL
    ADD1 -->|next_x1_wire| CTRL
    
    CTRL -. "Feedback Loop! Updates every 3 clock cycles" .-> MUX
    
    REG ===>|Live Output View| OUTPUT(["Output Vectors: <br/> current_x0, current_x1"]) ::: io
    
    class SP_CORE core;
    class ROW0,ROW1 row;
```
