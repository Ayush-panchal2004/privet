A = 10; % Amplitude of the sinewave
w = 0.25*pi; % Angular frequency in rad/sample
theta = 0; % The phase
alpha1 = 0.9; % The exponential decaying constant
alpha2 = 1.1; % The exponential growing constant

% Write the expression for the fundamental period of the sinusoid. Store it in variable N
N = 2*pi/w;

% Write the range of n such that 5 cycles of the sinusoid will be plotted. Store it in variable n
n = 0:5*(N-1);

% Write the equation for the sinusoid. Store it in variable x
% 1. Sinusoidal Sequence
% Equation: x[n] = A*sin(w*n + theta)
x = A * sin(w * n + theta);

% 2. Exponentially Decaying Sinusoid
% Equation: y[n] = A * alpha1^n * sin(w*n + theta)
y = A * (alpha1.^n) .* sin(w * n + theta);

% 3. Exponentially Growing Sinusoid
% Equation: z[n] = A * alpha2^n * sin(w*n + theta)
z = A * (alpha2.^n) .* sin(w * n + theta);

% 4. Exponentially Decaying Sequence
% Equation: x_decay[n] = alpha1^n
x_decay = alpha1.^n;

% 5. Exponentially Growing Sequence
% Equation: x_grow[n] = alpha2^n
x_grow = alpha2.^n;


stem(n, x, 'linewidth', 2);
grid
xlabel('n');
ylabel('Amplitude');
title('The plot of x[n] = 10sin(0.25\pi n)');


% Write the equation for the exponentially decaying sinusoid. Store it in variable y


figure(2);
stem(n, y, 'linewidth', 2);
grid
xlabel('n');
ylabel('Amplitude');
title('The plot of y[n] = 10*0.9^nsin(0.25\pi n)');

% Write the equation for the exponentially growing sinusoid. Store it in variable z


figure(3);
stem(n, z, 'linewidth', 2);
grid
xlabel('n');
ylabel('Amplitude');
title('The plot of z[n] = 10*1.1^nsin(0.25\pi n)');
 
