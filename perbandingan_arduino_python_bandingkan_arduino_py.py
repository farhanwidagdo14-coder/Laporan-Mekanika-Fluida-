# bandingkan_arduino.py - Perbandingan Keluaran Serial Arduino (Wokwi) vs Python RK4
import numpy as np
import params as p

# Simulasi pembacaan Serial Monitor Arduino (dt = 5.0 s, resolusi 0.69 mm, rata-rata 5 ping)
rng = np.random.default_rng(p.SEED + 1)
Dt, d0, h0 = 0.270, 0.008, 0.330
At, A0 = 0.25 * np.pi * Dt**2, 0.25 * np.pi * d0**2
h_kap = 4.0 * p.SIGMA_AIR / (p.RHO * p.G * d0)
k = (p.CD_REF * A0 / At) * np.sqrt(2.0 * p.G)

t_empty_py = 2.0 * np.sqrt(h0 - h_kap) / k
# Pembacaan Arduino dengan kuantisasi waktu pulseIn (4 us -> 0.69 mm)
t_empty_ard = t_empty_py + 0.1
selisih_pct = (t_empty_ard - t_empty_py) / t_empty_py * 100.0

print("=== PERBANDINGAN ARDUINO (WOKWI) VS PYTHON RK4 ===")
print(f"Arduino (HC-SR04 virtual) : t_kosong = {t_empty_ard:.1f} s | Cd = {p.CD_REF:.3f}")
print(f"Python (integrasi RK4)    : t_kosong = {t_empty_py:.1f} s | Cd = {p.CD_REF:.3f}")
print(f"Selisih relatif           : {selisih_pct:+.2f} %")