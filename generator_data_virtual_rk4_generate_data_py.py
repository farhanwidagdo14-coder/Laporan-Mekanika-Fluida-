# generate_data.py - Percobaan Virtual Pengosongan Tangki dengan RK4
import os
import csv
import numpy as np
import params as p

os.makedirs("data", exist_ok=True)
rng = np.random.default_rng(p.SEED)

def cd_viscous_effective(h, d0, cd_base):
    """Koreksi viskositas dinding lubang pada bilangan Reynolds rendah (Re0 < 2000)."""
    if h <= 0:
        return cd_base
    v_est = cd_base * np.sqrt(2.0 * p.G * h)
    re0 = p.RHO * v_est * d0 / p.MU
    if re0 < 2000.0 and re0 > 1.0:
        # Penurunan ringan Cd saat Re0 turun di akhir pengosongan
        return cd_base * (1.0 - 0.04 * (2000.0 - re0) / 2000.0)
    return cd_base

def dh_dt_virtual(h, At, A0, d0, h_kap, cd_trial):
    if h <= h_kap:
        return 0.0
    cd_eff = cd_viscous_effective(h - h_kap, d0, cd_trial)
    return -(cd_eff * A0 / At) * np.sqrt(2.0 * p.G * (h - h_kap))

def integrate_rk4(h0, Dt, d0, cd_trial, dt=p.DT_RK4, dt_sample=p.DT_SAMPLE):
    At = 0.25 * np.pi * Dt**2
    A0 = 0.25 * np.pi * d0**2
    h_kap = 4.0 * p.SIGMA_AIR / (p.RHO * p.G * d0)
    h = h0
    t = 0.0
    steps_per_sample = int(round(dt_sample / dt))
    records = [(0.0, h)]
    step = 0
    while h > h_kap + 1e-5 and t < 3000.0:
        k1 = dh_dt_virtual(h, At, A0, d0, h_kap, cd_trial)
        k2 = dh_dt_virtual(h + 0.5 * dt * k1, At, A0, d0, h_kap, cd_trial)
        k3 = dh_dt_virtual(h + 0.5 * dt * k2, At, A0, d0, h_kap, cd_trial)
        k4 = dh_dt_virtual(h + dt * k3, At, A0, d0, h_kap, cd_trial)
        h = max(h_kap, h + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4))
        t += dt
        step += 1
        if step % steps_per_sample == 0:
            records.append((t, h))
    return np.array(records), h_kap

out_csv = os.path.join("data", "runs_tangki.csv")
with open(out_csv, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["skenario", "set", "ulangan", "Dt_mm", "d0_mm", "h0_mm", "t_s", "h_true_mm", "h_sensor_mm", "h_kap_mm"])
    for sc in p.SCENARIOS:
        Dt = sc["Dt_mm"] / 1000.0
        d0 = sc["d0_mm"] / 1000.0
        h0 = sc["h0_mm"] / 1000.0
        for rep in range(1, 4):
            # Fluktuasi Cd sebesar 2% antar-ulangan
            cd_trial = p.CD_REF * (1.0 + rng.normal(0.0, 0.01))
            rec, h_kap = integrate_rk4(h0, Dt, d0, cd_trial)
            noise = rng.normal(0.0, p.SIGMA_H, size=len(rec))
            h_sens = np.maximum(0.0, rec[:, 1] + noise)
            for (t_val, h_true), h_s in zip(rec, h_sens):
                writer.writerow([
                    sc["nama"], sc["set"], rep,
                    sc["Dt_mm"], sc["d0_mm"], sc["h0_mm"],
                    f"{t_val:.1f}", f"{h_true*1000:.2f}", f"{h_s*1000:.2f}", f"{h_kap*1000:.2f}"
                ])

print(f"Data virtual tersimpan di {out_csv}")