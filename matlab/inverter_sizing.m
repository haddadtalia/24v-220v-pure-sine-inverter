%% MCE 571 - Option 4: 24V DC to 220V AC Pure Sine Wave Inverter (Apartment)
% Sizing calculations only. Section 3 corrects the transformer ratio in the
% report (see docs/CORRECTIONS.md); the other values match Chapter 2.
clear; clc;

%% 1. Apartment & system specifications
P_out = 2000;                % Nominal active power [W]
pf    = 0.80;                % Power factor (inductive)
S_out = P_out / pf;          % Apparent power -> 2500 VA
eta   = 0.88;                % Target overall efficiency
V_dc_nom = 24; V_dc_min = 21; V_dc_max = 28.8;   % Battery [V]
V_bus = 380;                 % Regulated DC bus [V]
V_ac_rms = 220; V_ac_pk = V_ac_rms*sqrt(2); f0 = 50; w0 = 2*pi*f0;

%% 2. Currents and equivalent load
I_ac_rms = S_out / V_ac_rms;  I_ac_pk = I_ac_rms*sqrt(2);
P_in = P_out / eta;  I_dc_nom = P_in/V_dc_nom;  I_dc_max = P_in/V_dc_min;
Z_mag = V_ac_rms^2 / S_out;  phi = acos(pf);
R_load = Z_mag*cos(phi);  X_load = Z_mag*sin(phi);  L_load = X_load/w0;

%% 3. Push-pull HF boost stage (24V -> 380V)
% D is the total on-time of both switches, so V_bus = n*D*V_in - V_rect
f_sw1 = 25e3; D_max = 0.85; V_rect = 4.0;   % two diode drops, bridge rectifier
n_calc = (V_bus + V_rect) / (D_max*V_dc_min);
n_tr = ceil(n_calc);
D = (V_bus + V_rect) ./ (n_tr*[V_dc_min V_dc_nom V_dc_max]);
V_diode = n_tr * V_dc_max;                  % reverse voltage on each diode

%% 4. DC link, H-bridge SPWM and LC filter (380V -> 220V RMS)
C_bus = 1360e-6; dV_bus = S_out/(w0*C_bus*V_bus);
f_sw2 = 20e3; ma = V_ac_pk / V_bus;
fc = 1000; dI_pp = 0.20*I_ac_pk;
Lf_calc = V_bus / (4*f_sw2*dI_pp);
Lf = 1.8e-3; Cf = 1/((2*pi*fc)^2*Lf);
R_damp = 20; C_damp = 14e-6;                % damping branch, chosen by simulation

%% 5. Summary
fprintf('Apparent power        %8.0f VA\n', S_out);
fprintf('Output current        %8.2f A RMS (%.2f A peak)\n', I_ac_rms, I_ac_pk);
fprintf('Battery current       %8.1f A nominal, %.1f A max\n', I_dc_nom, I_dc_max);
fprintf('Equivalent load       %8.2f ohm + %.1f mH\n', R_load, L_load*1e3);
fprintf('Turns ratio           %8.2f -> %d\n', n_calc, n_tr);
fprintf('Duty at 21/24/28.8 V  %8.2f / %.2f / %.2f\n', D);
fprintf('Diode reverse voltage %8.0f V\n', V_diode);
fprintf('DC-link ripple        %8.1f V pk-pk\n', dV_bus);
fprintf('Modulation index      %8.3f\n', ma);
fprintf('Filter inductor       %8.2f mH min -> %.1f mH\n', Lf_calc*1e3, Lf*1e3);
fprintf('Filter capacitor      %8.2f uF -> 14 uF\n', Cf*1e6);
fprintf('Damping branch        %8.0f ohm + %.0f uF\n', R_damp, C_damp*1e6);
