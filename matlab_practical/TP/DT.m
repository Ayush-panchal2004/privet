% -------------------------------------------------------------------------
% KINETIC MOLECULAR DYNAMICS: D-T FUSION PLASMA (FIXED)
% -------------------------------------------------------------------------
% Fixes: 
% 1. "Value must be a handle" error resolved by object pooling.
% 2. Animation loop optimized for continuous playback.
% -------------------------------------------------------------------------

clear; clc; close all;

% --- 1. SIMULATION CONFIGURATION ---
N_D = 40;       % Number of Deuterium Ions
N_T = 40;       % Number of Tritium Ions
L = 100;        % Box Size
dt = 0.01;      % Time Step
T_target = 5.0; % Initial Temp

% Physics Constants
k_coulomb = 500;    
r_fusion = 2.0;     
E_fusion = 200;     
P_tunnel_base = 0.05; 

% --- 2. INITIALIZATION ---
N = N_D + N_T;
mass = [2*ones(N_D,1); 3*ones(N_T,1)]; 
type = [ones(N_D,1); 2*ones(N_T,1)]; % 1=D, 2=T

pos = (rand(N, 2) - 0.5) * L * 0.8; 
vel = randn(N, 2) * sqrt(T_target);
acc = zeros(N, 2);

% --- 3. VISUALIZATION SETUP ---
fig = figure('Units', 'normalized', 'Position', [0.1 0.1 0.8 0.8], 'Color', 'k');

% Main Chamber Plot (Top 75%)
ax1 = subplot(4, 1, [1 2 3]); 
set(ax1, 'Color', 'k', 'XColor', 'w', 'YColor', 'w', 'NextPlot', 'add'); % Crucial: NextPlot add
axis equal; xlim([-L/2 L/2]); ylim([-L/2 L/2]);
grid on; ax1.GridColor = [0.3 0.3 0.3];
box on;

% Particle Graphics Handles
h_D = plot(ax1, NaN, NaN, 'o', 'MarkerSize', 8, 'MarkerFaceColor', 'c', 'Color', 'none');
h_T = plot(ax1, NaN, NaN, 'o', 'MarkerSize', 10, 'MarkerFaceColor', 'm', 'Color', 'none');
h_He = plot(ax1, NaN, NaN, 'o', 'MarkerSize', 12, 'MarkerFaceColor', 'y', 'Color', 'y');
h_n = plot(ax1, NaN, '.', 'MarkerSize', 5, 'Color', 'w');

% The Fusion Flash Handle (Initially invisible)
h_flash = plot(ax1, NaN, NaN, 'p', 'MarkerSize', 30, 'MarkerFaceColor', 'w', 'MarkerEdgeColor', 'y');

title_handle = title(ax1, 'Initializing Plasma...', 'Interpreter', 'latex', 'Color', 'w', 'FontSize', 16);

% Statistics Plot (Bottom 25%)
ax2 = subplot(4, 1, 4);
set(ax2, 'Color', 'k', 'XColor', 'w', 'YColor', 'w', 'NextPlot', 'add');
energy_line = animatedline(ax2, 'Color', 'r', 'LineWidth', 2);
ylabel('System Energy', 'Color', 'w'); xlabel('Time Steps', 'Color', 'w');
grid on;

% --- 4. MAIN LOOP ---
step = 0;
fusion_count = 0;
disp('Plasma Ignition Sequence Start... (Close window to stop)');

while isvalid(fig)
    step = step + 1;
    
    % --- A. CALCULATE FORCES (Vectorized Coulomb) ---
    acc_new = zeros(N, 2);
    active_idx = find(type <= 2); 
    
    for i = 1:length(active_idx)
        idx = active_idx(i);
        r_vec = pos(active_idx, :) - pos(idx, :); 
        r_sq = sum(r_vec.^2, 2);
        
        epsilon = 1.0; 
        inv_r3 = (r_sq + epsilon).^(-1.5);
        
        fx = k_coulomb * r_vec(:,1) .* inv_r3;
        fy = k_coulomb * r_vec(:,2) .* inv_r3;
        
        fx(r_sq == 0) = 0; fy(r_sq == 0) = 0;
        
        acc_new(idx, 1) = -sum(fx) / mass(idx);
        acc_new(idx, 2) = -sum(fy) / mass(idx);
    end
    
    % Confinement
    r_center = sqrt(sum(pos.^2, 2));
    confine_mask = r_center > L/2;
    acc_new(confine_mask, :) = acc_new(confine_mask, :) - 5 * pos(confine_mask, :);
    
    % --- B. INTEGRATOR (Velocity Verlet) ---
    vel = vel + 0.5 * acc * dt;
    pos = pos + vel * dt;
    acc = acc_new;
    vel = vel + 0.5 * acc * dt;
    
    % --- C. FUSION LOGIC ---
    d_idx = find(type == 1);
    t_idx = find(type == 2);
    flash_pos = [NaN, NaN]; % Reset flash
    
    for i = 1:length(d_idx)
        for j = 1:length(t_idx)
            id_D = d_idx(i); id_T = t_idx(j);
            r_vec = pos(id_D,:) - pos(id_T,:);
            dist = norm(r_vec);
            
            if dist < r_fusion
                v_rel = norm(vel(id_D,:) - vel(id_T,:));
                if rand() < (P_tunnel_base * v_rel)
                    % FUSION EVENT
                    fusion_count = fusion_count + 1;
                    
                    % Physics Update
                    p_center = (pos(id_D,:) + pos(id_T,:)) / 2;
                    v_center = (mass(id_D)*vel(id_D,:) + mass(id_T)*vel(id_T,:)) / 5;
                    
                    type(id_D) = 3; mass(id_D) = 4; pos(id_D,:) = p_center; % Alpha
                    type(id_T) = 4; mass(id_T) = 1; pos(id_T,:) = p_center; % Neutron
                    
                    % Energy Release
                    dir = r_vec / dist;
                    vel(id_D,:) = v_center - dir * sqrt(2*E_fusion*0.2/4); 
                    vel(id_T,:) = v_center + dir * sqrt(2*E_fusion*0.8/1); 
                    
                    % Set Flash Position (Show for this frame)
                    flash_pos = p_center;
                end
            end
        end
    end
    
    % --- D. VISUALIZATION UPDATE ---
    % Update Flash (Star)
    set(h_flash, 'XData', flash_pos(1), 'YData', flash_pos(2));

    if mod(step, 2) == 0
        set(h_D, 'XData', pos(type==1,1), 'YData', pos(type==1,2));
        set(h_T, 'XData', pos(type==2,1), 'YData', pos(type==2,2));
        set(h_He, 'XData', pos(type==3,1), 'YData', pos(type==3,2));
        set(h_n, 'XData', pos(type==4,1), 'YData', pos(type==4,2));
        
        sys_E = 0.5 * sum(sum(mass .* vel.^2));
        
        set(title_handle, 'String', sprintf('Events: %d | Energy: %.1f keV', fusion_count, sys_E/1000));
        addpoints(energy_line, step, sys_E);
        
        drawnow; % Ensure frame is drawn
    end
end