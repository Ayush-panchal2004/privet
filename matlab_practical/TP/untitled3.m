% -------------------------------------------------------------------------
% EXPLICIT PARTICLE FUSION SIMULATION (Proton-Neutron-Electron)
% -------------------------------------------------------------------------
% System: Classical Molecular Dynamics with Nuclear Potentials
% Particles: 
%   - Proton (Red, +)
%   - Neutron (Gray, 0)
%   - Electron (Blue, -)
% Forces:
%   - Softened Coulomb (Electrostatic)
%   - Short-Range Strong Force (Yukawa Potential)
% -------------------------------------------------------------------------

clear; clc; close all;

% --- 1. PHYSICS TUNING ---
% We use "Simulation Units" for stability, not SI units.
k_coulomb = 200;    % Strength of EM force
k_strong = 8000;    % Strength of Strong Nuclear Force (Huge!)
range_strong = 1.5; % Range of strong force (very short)
dt = 0.002;         % Time step (Needs to be small for fast electrons)

% Particle Properties: [Mass, Charge, Radius, Type]
% Types: 1=Proton, 2=Neutron, 3=Electron
% Note: We make electrons heavier (0.1) than real life (0.0005) 
% so the simulation doesn't need nanosecond time steps.
props = [ 
    1.0,  1,  0.4, 1;   % Proton
    1.0,  0,  0.4, 2;   % Neutron
    0.05, -1, 0.2, 3    % Electron (Light & Fast)
];

% --- 2. SETUP ATOMS ---
% We build the atoms manually by placing p, n, e

% ATOM 1: DEUTERIUM (1p, 1n, 1e)
% Nucleus
p1 = [ -15, 0.5,  15, 0, 1]; % [x, y, vx, vy, type]
n1 = [ -15, -0.5, 15, 0, 2];
% Electron (Orbiting)
e1 = [ -15, 3.0,  17, 0, 3]; 

% ATOM 2: TRITIUM (1p, 2n, 1e)
% Nucleus (approaching from right)
p2 = [ 15, 0,    -15, 0, 1];
n2 = [ 15, 0.8,  -15, 0, 2];
n3 = [ 15, -0.8, -15, 0, 2];
% Electron (Orbiting)
e2 = [ 15, -3.0, -13, 0, 3];

% Combine into State Matrix
% Columns: [x, y, vx, vy, type, mass, charge, radius]
particles = [p1; n1; e1; p2; n2; n3; e2];

% Append Mass, Charge, Radius based on Type
for i = 1:size(particles, 1)
    type = particles(i, 5);
    particles(i, 6:8) = props(type, 1:3);
end

N = size(particles, 1);

% --- 3. VISUALIZATION SETUP ---
fig = figure('Units', 'normalized', 'Position', [0.1 0.1 0.8 0.8], 'Color', 'k');
ax = axes('Position', [0.05 0.05 0.9 0.9], 'Color', 'k');
hold on;
axis equal; xlim([-30 30]); ylim([-15 15]);
grid on; ax.GridColor = [0.2 0.2 0.2];

% Graphics Objects
h_p = plot(NaN, NaN, 'o', 'MarkerSize', 12, 'MarkerFaceColor', 'r', 'Color', 'none'); % Protons
h_n = plot(NaN, NaN, 'o', 'MarkerSize', 10, 'MarkerFaceColor', [0.7 0.7 0.7], 'Color', 'none'); % Neutrons
h_e = plot(NaN, NaN, '.', 'MarkerSize', 15, 'Color', 'c'); % Electrons

% Trails (for orbits)
h_trail = animatedline('Color', 'c', 'LineWidth', 0.5, 'MaximumNumPoints', 100);

title_h = title('Initializing D-T Collision...', 'Color', 'w', 'FontSize', 16, 'Interpreter', 'latex');
txt_force = text(-28, 13, 'Forces Active', 'Color', 'w', 'FontSize', 10);

% --- 4. SIMULATION LOOP ---
% Integrator: Semi-Implicit Euler (Symplectic-ish)
disp('Starting Explicit Particle Simulation...');
has_fused = false;

while isvalid(fig)
    
    % A. RESET ACCELERATIONS
    fx = zeros(N, 1);
    fy = zeros(N, 1);
    
    % B. CALCULATE FORCES (N-Body)
    for i = 1:N
        for j = i+1:N
            % Distance Vector
            dx = particles(j, 1) - particles(i, 1);
            dy = particles(j, 2) - particles(i, 2);
            dist_sq = dx^2 + dy^2;
            dist = sqrt(dist_sq);
            
            % Normalized Direction
            nx = dx / dist;
            ny = dy / dist;
            
            % 1. ELECTROSTATIC FORCE (Coulomb)
            % F = k * q1 * q2 / r^2
            % Softening (dist_sq + 0.1) prevents infinity when particles touch
            q1 = particles(i, 7); q2 = particles(j, 7);
            if q1 ~= 0 && q2 ~= 0 % Neutrons have 0 charge
                F_elec = -k_coulomb * q1 * q2 / (dist_sq + 0.5);
                
                % Apply Force
                fx(i) = fx(i) - F_elec * nx;
                fy(i) = fy(i) - F_elec * ny;
                fx(j) = fx(j) + F_elec * nx;
                fy(j) = fy(j) + F_elec * ny;
            end
            
            % 2. STRONG NUCLEAR FORCE (Yukawa)
            % Only acts between Nucleons (Types 1 & 2)
            t1 = particles(i, 5); t2 = particles(j, 5);
            if t1 <= 2 && t2 <= 2
                % Attractive potential: F = A * exp(-r/r0)
                if dist < 4.0 % Optimization: Cutoff at 4 units
                    F_nuc = k_strong * exp(-dist / range_strong);
                    
                    % It pulls them TOGETHER (Positive attraction)
                    fx(i) = fx(i) + F_nuc * nx;
                    fy(i) = fy(i) + F_nuc * ny;
                    fx(j) = fx(j) - F_nuc * nx;
                    fy(j) = fy(j) - F_nuc * ny;
                end
            end
        end
    end
    
    % C. UPDATE PHYSICS (Velocity Verlet / Euler)
    for i = 1:N
        mass = particles(i, 6);
        ax_i = fx(i) / mass;
        ay_i = fy(i) / mass;
        
        % Update Velocity
        particles(i, 3) = particles(i, 3) + ax_i * dt;
        particles(i, 4) = particles(i, 4) + ay_i * dt;
        
        % Update Position
        particles(i, 1) = particles(i, 1) + particles(i, 3) * dt;
        particles(i, 2) = particles(i, 2) + particles(i, 4) * dt;
    end
    
    % D. CHECK FOR FUSION EVENT (Visualization Trigger)
    % If the two Protons get incredibly close, Fusion has occurred
    p_indices = find(particles(:,5) == 1);
    dx_pp = particles(p_indices(1),1) - particles(p_indices(2),1);
    dy_pp = particles(p_indices(1),2) - particles(p_indices(2),2);
    dist_pp = sqrt(dx_pp^2 + dy_pp^2);
    
    if dist_pp < 1.0 && ~has_fused
        has_fused = true;
        
        % NUCLEAR ENERGY RELEASE (Kick the particles)
        % We simulate the exothermic reaction by adding random velocity to everything
        particles(:, 3) = particles(:, 3) + randn(N,1) * 20; 
        particles(:, 4) = particles(:, 4) + randn(N,1) * 20;
        
        % Visual Flash
        h_flash = plot(mean(particles(p_indices,1)), mean(particles(p_indices,2)), ...
            'p', 'MarkerSize', 50, 'MarkerFaceColor', 'y', 'MarkerEdgeColor', 'w');
        text(0, 5, 'FUSION DETECTED!', 'Color', 'y', 'FontSize', 20, 'HorizontalAlignment', 'center');
        pause(0.1); delete(h_flash);
    end
    
    % E. UPDATE GRAPHICS
    % Update Protons
    idx_p = particles(:,5) == 1;
    set(h_p, 'XData', particles(idx_p, 1), 'YData', particles(idx_p, 2));
    
    % Update Neutrons
    idx_n = particles(:,5) == 2;
    set(h_n, 'XData', particles(idx_n, 1), 'YData', particles(idx_n, 2));
    
    % Update Electrons
    idx_e = particles(:,5) == 3;
    set(h_e, 'XData', particles(idx_e, 1), 'YData', particles(idx_e, 2));
    
    % Add Electron Trails
    addpoints(h_trail, particles(idx_e, 1), particles(idx_e, 2));
    
    % Update Text
    if has_fused
        status = 'Status: FUSED (He-4 + n)';
        color_status = 'g';
    else
        status = sprintf('Status: Approaching (Dist: %.2f fm)', dist_pp);
        color_status = 'w';
    end
    set(title_h, 'String', status, 'Color', color_status);
    
    drawnow limitrate;
end