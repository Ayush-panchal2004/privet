% -------------------------------------------------------------------------
% SLOW-MOTION QUANTUM SIMULATION: 2D DOUBLE SLIT
% -------------------------------------------------------------------------
% Method: Spectral Split-Step Fourier Method (SSFM)
% Integrator: Strang Splitting (2nd Order) - STABLE
% Speed: High-Speed Camera Mode (Fine time steps)
% -------------------------------------------------------------------------

clear; clc; close all;

% --- 1. SIMULATION PARAMETERS ---
Nx = 400; Ny = 400;     
Lx = 60;  Ly = 60;      
dx = Lx/Nx; dy = Ly/Ny;

x = linspace(-Lx/2, Lx/2, Nx);
y = linspace(-Ly/2, Ly/2, Ny);
[X, Y] = meshgrid(x, y);

% --- SLOW MOTION SETTINGS ---
dt = 0.015;      % Smaller step = Slower, smoother animation
t_max = 14;      % Longer duration to see the ripples fade

hbar = 1; m = 1;

% --- 2. POTENTIAL LANDSCAPE ---
V0 = 100; 
V = zeros(Nx, Ny);

% Geometry
wall_x = 5; thickness = 2;
slit_w = 3.0; slit_sep = 7.0;

% Define Wall & Slits
is_wall = abs(X - wall_x) < thickness/2;
is_slit = (abs(Y - slit_sep/2) < slit_w/2) | (abs(Y + slit_sep/2) < slit_w/2);
V(is_wall & ~is_slit) = V0;

% --- 3. ABSORBING BOUNDARIES ---
R = sqrt(X.^2 + Y.^2);
mask_radius = Lx/2 - 5;
W = 50 * (R - mask_radius).^2 .* (R > mask_radius);
V_complex = V - 1i*W;

% --- 4. INITIAL STATE ---
x0 = -15;    
k0 = 3.5;    
sigma = 2.5; 

psi = exp(-((X-x0).^2 + Y.^2) / (2*sigma^2)) .* exp(1i * k0 * X);
psi = psi / sqrt(sum(sum(abs(psi).^2)) * dx * dy); 

% --- 5. PRE-COMPUTE OPERATORS ---
kx = (2*pi/Lx) * [0:Nx/2-1 -Nx/2:-1];
ky = (2*pi/Ly) * [0:Ny/2-1 -Ny/2:-1];
[KX, KY] = meshgrid(kx, ky);
K2 = KX.^2 + KY.^2;

UK = exp(-1i * (hbar*K2/(2*m)) * dt);
UV_half = exp(-1i * V_complex * (dt/2) / hbar);

% --- 6. VISUALIZATION SETUP ---
fig = figure('Units', 'normalized', 'Position', [0.1 0.1 0.8 0.7], 'Color', 'k');

% Heatmap
ax1 = subplot(1, 4, [1 2 3]);
h_img = imagesc(x, y, abs(psi).^2);
set(gca, 'YDir', 'normal', 'Color', 'k');
colormap(ax1, hot(512));
caxis([0 0.05]); 
axis equal; axis tight; axis off;
hold on;
contour(x, y, V, [1 1], 'Color', [0.5 0.5 0.5]); 
title_h = title('Initializing...', 'Color', 'w', 'FontSize', 16, 'Interpreter', 'latex');

% Stability Graph
ax2 = subplot(1, 4, 4);
norm_line = animatedline('Color', 'g', 'LineWidth', 2);
set(gca, 'Color', 'k', 'XColor', 'w', 'YColor', 'w');
ylabel('Total Probability', 'Color', 'w'); xlabel('Time', 'Color', 'w');
ylim([0.8 1.05]); grid on;
ax2.GridColor = [1 1 1]; ax2.GridAlpha = 0.3;

% --- 7. SLOW MOTION LOOP ---
disp('Simulation running in Slow Motion... (Close window to stop)');
time_steps = 0:dt:t_max;

for idx = 1:length(time_steps)
    t = time_steps(idx);
    if ~isvalid(h_img), break; end 
    
    % Strang Splitting
    psi = UV_half .* psi;
    psi = ifft2(UK .* fft2(psi));
    psi = UV_half .* psi;
    
    % --- UPDATE EVERY FRAME (For smoothness) ---
    prob = abs(psi).^2;
    curr_norm = sum(sum(prob)) * dx * dy;
    
    set(h_img, 'CData', prob);
    set(title_h, 'String', sprintf('Time: %.2f | Norm: %.4f', t, curr_norm));
    addpoints(norm_line, t, curr_norm);
    
    % Force MATLAB to draw immediately (controls speed)
    drawnow; 
end