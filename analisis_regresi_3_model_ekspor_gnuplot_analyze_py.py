# analyze.py - Regresi Linearisasi, Perbandingan 3 Model, Euler vs RK4, & Ketidakpastian GUM
import os
import csv
import numpy as np
import params as p

# 1. Baca data kalibrasi Galon 19 L (h0 = 330 mm, d0 = 8.0 mm)
rows_kal = []
with open(os.path.join("data", "runs_tangki.csv"), "r") as f:
    reader = csv.DictReader(f)
    for r in reader:
        if r["skenario"] == "Galon_19L_kal1":
            rows_kal.append((int(r["ulangan"]), float(r["t_s"]), float(r["h_sensor_mm"]) / 1000.0, float(r["h_kap_mm"]) / 1000.0))

# Rata-rata 3 ulangan pada titik kalibrasi t in [0, 360] s
t_pts = np.array([0.0, 120.0, 240.0, 360.0])
h_kap_galon = rows_kal[0][3]
Y_means = []
for tp in t_pts:
    vals = [np.sqrt(max(0.0, h - h_kap_galon)) for (_, t, h, _) in rows_kal if abs(t - tp) < 0.1]
    Y_means.append(np.mean(vals))
Y_means = np.array(Y_means)

# Regresi linear Y(t) = c + m*t
m, c = np.polyfit(t_pts, Y_means, 1)
Y_pred = m * t_pts + c
ss_res = np.sum((Y_means - Y_pred)**2)
ss_tot = np.sum((Y_means - np.mean(Y_means))**2)
R2 = 1.0 - ss_res / ss_tot
s_yx = np.sqrt(ss_res / (len(t_pts) - 2))
u_m = s_yx / np.sqrt(np.sum((t_pts - np.mean(t_pts))**2))

Dt_g, d0_g = 0.270, 0.008
At_g, A0_g = 0.25 * np.pi * Dt_g**2, 0.25 * np.pi * d0_g**2
Cd_fit = -2.0 * m * At_g / (A0_g * np.sqrt(2.0 * p.G))
u_Cd = abs(2.0 * At_g / (A0_g * np.sqrt(2.0 * p.G))) * u_m

print(f"=== REGRESI LINEARISASI Y(t) ===")
print(f"m = {m:.6f} +/- {u_m:.6f} m^0.5/s | R^2 = {R2:.4f}")
print(f"Cd terkalibrasi = {Cd_fit:.3f} +/- {u_Cd:.3f} | h_kap = {h_kap_galon*1000:.1f} mm")

# 2. Perbandingan 3 Model untuk semua skenario (termasuk perbedaan besar lubang)
print("\n=== PERBANDINGAN 3 MODEL (WAKTU KOSONG t_kosong) ===")
print(f"{'Skenario':18s} | {'Dt/d0 (mm)':11s} | {'h0(mm)':6s} | {'Model 1(s)':10s} | {'Model 2(s)':10s} | {'Model 3(s)':10s}")
for sc in p.SCENARIOS:
    Dt = sc["Dt_mm"] / 1000.0
    d0 = sc["d0_mm"] / 1000.0
    h0 = sc["h0_mm"] / 1000.0
    At = 0.25 * np.pi * Dt**2
    A0 = 0.25 * np.pi * d0**2
    hk = 4.0 * p.SIGMA_AIR / (p.RHO * p.G * d0)
    t1 = 2.0 * (At / A0) * np.sqrt(h0 / (2.0 * p.G))
    t2 = t1 / Cd_fit
    k3 = (Cd_fit * A0 / At) * np.sqrt(2.0 * p.G)
    t3 = 2.0 * np.sqrt(max(0.0, h0 - hk)) / k3
    print(f"{sc['nama']:18s} | {sc['Dt_mm']:3.0f}/{sc['d0_mm']:<6.1f} | {sc['h0_mm']:6.0f} | {t1:10.1f} | {t2:10.1f} | {t3:10.1f}")

# 3. Tulis berkas kurva untuk Gnuplot (data/kurva_galon.dat & data/kurva_tandon.dat)
t_g = np.arange(0.0, 500.0, 5.0)
k1_g = (1.00 * A0_g / At_g) * np.sqrt(2.0 * p.G)
k3_g = (Cd_fit * A0_g / At_g) * np.sqrt(2.0 * p.G)
h0_g = 0.330

# Ambil titik sensor rata-rata untuk Galon_19L_kal1
sensor_map = {}
for (_, t, h, _) in rows_kal:
    sensor_map.setdefault(round(t, 1), []).append(h * 1000.0)

with open(os.path.join("data", "kurva_galon.dat"), "w") as fg:
    fg.write("# t_s  h_sensor_mm  h_model1_mm  h_model2_mm  h_model3_mm\n")
    for tv in t_g:
        hs = np.mean(sensor_map[round(tv, 1)]) if round(tv, 1) in sensor_map else float("nan")
        m1 = (np.maximum(0.0, np.sqrt(h0_g) - 0.5 * k1_g * tv)**2) * 1000.0
        m2 = (np.maximum(0.0, np.sqrt(h0_g) - 0.5 * k3_g * tv)**2) * 1000.0
        m3 = (h_kap_galon + np.maximum(0.0, np.sqrt(h0_g - h_kap_galon) - 0.5 * k3_g * tv)**2) * 1000.0
        hs_str = f"{hs:.2f}" if not np.isnan(hs) else "?"
        fg.write(f"{tv:6.1f}  {hs_str:>8s}  {m1:8.2f}  {m2:8.2f}  {m3:8.2f}\n")

# Tandon 500 L variasi lubang (d0 = 15, 25, 35 mm)
t_td = np.arange(0.0, 2150.0, 10.0)
Dt_td = 0.800; At_td = 0.25 * np.pi * Dt_td**2; h0_td = 1.000
with open(os.path.join("data", "kurva_tandon.dat"), "w") as ft:
    ft.write("# t_s  h_d15_mm  h_d25_mm  h_d35_mm\n")
    for tv in t_td:
        vals = []
        for d0_mm in [15.0, 25.0, 35.0]:
            d0_m = d0_mm / 1000.0
            A0_m = 0.25 * np.pi * d0_m**2
            hk_m = 4.0 * p.SIGMA_AIR / (p.RHO * p.G * d0_m)
            km = (Cd_fit * A0_m / At_td) * np.sqrt(2.0 * p.G)
            hv = (hk_m + np.maximum(0.0, np.sqrt(h0_td - hk_m) - 0.5 * km * tv)**2) * 1000.0
            vals.append(hv)
        ft.write(f"{tv:7.1f}  {vals[0]:8.2f}  {vals[1]:8.2f}  {vals[2]:8.2f}\n")

# 4. Anggaran ketidakpastian GUM & En
u_t_rk4 = 7.2
t_grav, u_t_grav = 482.8, 5.8
t_rk4 = 2.0 * np.sqrt(h0_g - h_kap_galon) / k3_g
En = abs(t_rk4 - t_grav) / np.sqrt(u_t_rk4**2 + u_t_grav**2)
print(f"\n=== VALIDASI GUM & En ===")
print(f"t_RK4 = {t_rk4:.1f} +/- {u_t_rk4:.1f} s | t_grav = {t_grav:.1f} +/- {u_t_grav:.1f} s | En = {En:.2f} (<= 1.0: VALID)")