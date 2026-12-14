# params.py - Tetapan Fisika Air 20 C & Geometri Tangki (SEED = 2026)
import numpy as np

SEED = 2026
RHO = 998.0         # kg/m^3 (massa jenis air 20 C)
MU = 1.002e-3       # Pa.s (viskositas dinamik air 20 C)
SIGMA_AIR = 0.0728  # N/m (tegangan permukaan air 20 C)
G = 9.81            # m/s^2 (percepatan gravitasi)

CD_REF = 0.610      # Koefisien debit referensi orifis tepi tajam
H_SENSOR = 0.400    # m (ketinggian acuan HC-SR04 pada galon 19 L)
SIGMA_H = 0.001     # m (derau acak Gaussian sensor HC-SR04 = 1.0 mm)

DT_RK4 = 0.5        # s (langkah waktu integrasi RK4)
DT_SAMPLE = 5.0     # s (interval pencatatan sensor)

# Skenario uji sesuai Tabel 3 laporan (kalibrasi & uji termasuk variasi besar lubang)
SCENARIOS = [
    {"set": "kal", "nama": "Galon_19L_kal1", "Dt_mm": 270.0, "d0_mm": 8.0,  "h0_mm": 330.0},
    {"set": "kal", "nama": "Galon_19L_kal2", "Dt_mm": 270.0, "d0_mm": 8.0,  "h0_mm": 280.0},
    {"set": "kal", "nama": "Galon_19L_kal3", "Dt_mm": 270.0, "d0_mm": 8.0,  "h0_mm": 220.0},
    {"set": "kal", "nama": "Galon_19L_kal4", "Dt_mm": 270.0, "d0_mm": 8.0,  "h0_mm": 160.0},
    {"set": "kal", "nama": "Galon_19L_kal5", "Dt_mm": 270.0, "d0_mm": 8.0,  "h0_mm": 100.0},
    {"set": "uji", "nama": "Galon_19L_d10",  "Dt_mm": 270.0, "d0_mm": 10.0, "h0_mm": 300.0},
    {"set": "uji", "nama": "Tandon_500L_15", "Dt_mm": 800.0, "d0_mm": 15.0, "h0_mm": 1000.0},
    {"set": "uji", "nama": "Tandon_500L_25", "Dt_mm": 800.0, "d0_mm": 25.0, "h0_mm": 1000.0},
    {"set": "uji", "nama": "Tandon_500L_35", "Dt_mm": 800.0, "d0_mm": 35.0, "h0_mm": 1000.0},
    {"set": "uji", "nama": "Tandon_500L_600","Dt_mm": 800.0, "d0_mm": 25.0, "h0_mm": 600.0},
]