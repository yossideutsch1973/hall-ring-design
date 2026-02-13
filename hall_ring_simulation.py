#!/usr/bin/env python3
"""
Rigorous simulation: 8-channel Hall ring 6-DOF F/T sensor.
1. Rigid-body deformation: annular flexure (OD 50mm, ID 15mm, h=1mm) under F/T
   - K_z = E*A_eff/h, K_shear = G*A_eff/h, K_θ = G*A*R²/h, K_Tz = G*J/h
2. Magnetic: dipole B_z = (μ0*m/4π)(2d²-ρ²)/(d²+ρ²)^(5/2), DRV5055 V=VQ+S*B

Geometry: PCB OD=50mm ID=15mm, 8 sensors on PCD 25mm, 1mm gap, magnet ring above.
Run: python3 hall_ring_simulation.py
Output: simulation_results.json (in same folder)
"""

import numpy as np
from dataclasses import dataclass
from typing import Tuple, List
import json
import os

MU0 = 4 * np.pi * 1e-7  # H/m


@dataclass
class FlexureParams:
    Ro_m: float = 25e-3
    Ri_m: float = 7.5e-3
    h_m: float = 1e-3
    E_Pa: float = 0.5e6
    nu: float = 0.49
    hole_fraction: float = 0.7


def annulus_area(Ro: float, Ri: float) -> float:
    return np.pi * (Ro**2 - Ri**2)


def effective_area(p: FlexureParams) -> float:
    return annulus_area(p.Ro_m, p.Ri_m) * (1 - p.hole_fraction)


def K_compression(p: FlexureParams) -> float:
    return p.E_Pa * effective_area(p) / p.h_m


def K_tilting(p: FlexureParams) -> float:
    G = p.E_Pa / (2 * (1 + p.nu))
    R_mean = (p.Ro_m + p.Ri_m) / 2
    return G * effective_area(p) * R_mean**2 / p.h_m


def K_shear(p: FlexureParams) -> float:
    G = p.E_Pa / (2 * (1 + p.nu))
    return G * effective_area(p) / p.h_m


def K_torsion(p: FlexureParams) -> float:
    G = p.E_Pa / (2 * (1 + p.nu))
    J = (np.pi / 2) * (p.Ro_m**4 - p.Ri_m**4) * (1 - p.hole_fraction)
    return G * J / p.h_m


def deformations_at_sensors(p: FlexureParams, Fx: float, Fy: float, Fz: float,
                            Tx: float, Ty: float, Tz: float,
                            n_sensors: int = 8, r_sensor: float = 12.5e-3) -> np.ndarray:
    Kz, Ks, Kt, Ktz = K_compression(p), K_shear(p), K_tilting(p), K_torsion(p)
    delta_h, theta_x, theta_y = Fz / Kz, Tx / Kt, Ty / Kt
    theta_z, delta_x, delta_y = Tz / Ktz, Fx / Ks, Fy / Ks
    phi = np.linspace(0, 2 * np.pi, n_sensors, endpoint=False)
    x, y = r_sensor * np.cos(phi), r_sensor * np.sin(phi)
    dz = -delta_h - theta_x * y + theta_y * x
    dx, dy = delta_x - theta_z * y, delta_y + theta_z * x
    return np.column_stack([dx, dy, dz])


@dataclass
class MagnetParams:
    m_A_m2: float = 1e-4
    d0_m: float = 1e-3


def Bz_dipole_on_axis(m: float, d: float) -> float:
    return MU0 * m / (2 * np.pi * d**3)


def Bz_dipole_off_axis(m: float, d: float, rho: float) -> float:
    r_sq = d**2 + rho**2
    if r_sq < 1e-18:
        return 0.0
    return (MU0 * m / (4 * np.pi)) * (2 * d**2 - rho**2) / (r_sq**2.5)


def B_at_sensors(mag: MagnetParams, delta: np.ndarray, magnet_poles: List[int]) -> np.ndarray:
    n = len(delta)
    B = np.zeros(n)
    for i in range(n):
        dx, dy, dz = delta[i, 0], delta[i, 1], delta[i, 2]
        d = max(mag.d0_m - dz, 0.2e-3)
        rho = np.sqrt(dx**2 + dy**2)
        pole = magnet_poles[i] if i < len(magnet_poles) else 1
        B[i] = pole * Bz_dipole_off_axis(mag.m_A_m2, d, rho)
    return B


@dataclass
class DRV5055Params:
    S_mV_mT: float = 100.0
    VQ: float = 2.5
    VCC: float = 5.0
    B_noise_mT: float = 0.12
    n_bits: int = 16


def voltage_from_B(B_T: np.ndarray, drv: DRV5055Params) -> np.ndarray:
    return drv.VQ + (drv.S_mV_mT / 1e3) * (B_T * 1e3)


def add_noise(V: np.ndarray, drv: DRV5055Params, rng: np.random.Generator) -> np.ndarray:
    sigma_V = drv.B_noise_mT * drv.S_mV_mT / 4000
    V_noisy = V + rng.normal(0, sigma_V, V.shape)
    return np.round(V_noisy / (drv.VCC / (2**drv.n_bits))) * (drv.VCC / (2**drv.n_bits))


def build_calibration_matrix(p_flex: FlexureParams, mag: MagnetParams,
                            drv: DRV5055Params, magnet_poles: List[int],
                            delta_force: float = 2.0, delta_torque: float = 0.02) -> np.ndarray:
    W = np.zeros((6, 8))
    load0, n_sensors, r_sensor = np.zeros(6), 8, 12.5e-3
    d0 = deformations_at_sensors(p_flex, *load0, n_sensors, r_sensor)
    V0 = voltage_from_B(B_at_sensors(mag, d0, magnet_poles), drv)
    for i in range(6):
        load = load0.copy()
        load[i] = delta_force if i < 3 else delta_torque
        d1 = deformations_at_sensors(p_flex, *load, n_sensors, r_sensor)
        V1 = voltage_from_B(B_at_sensors(mag, d1, magnet_poles), drv)
        W[i, :] = (V1 - V0) / load[i]
    return W


def estimate_FT(dV: np.ndarray, W: np.ndarray, reg: float = 1e-6) -> np.ndarray:
    H = W.T
    return np.linalg.solve(H.T @ H + reg * np.eye(6), H.T @ dV)


def noise_floor_simulation(p_flex: FlexureParams, mag: MagnetParams,
                           drv: DRV5055Params, magnet_poles: List[int],
                           n_trials: int = 500) -> dict:
    rng = np.random.default_rng()
    W = build_calibration_matrix(p_flex, mag, drv, magnet_poles)
    d0 = deformations_at_sensors(p_flex, 0, 0, 0, 0, 0, 0)
    V0 = voltage_from_B(B_at_sensors(mag, d0, magnet_poles), drv)
    reg = 1e-9 * (np.linalg.norm(W) ** 2)
    F_est = [estimate_FT(add_noise(V0, drv, rng) - V0, W, reg) for _ in range(n_trials)]
    sigma_F = np.std(F_est, axis=0)
    return {
        "sigma_Fx_N": float(sigma_F[0]), "sigma_Fy_N": float(sigma_F[1]), "sigma_Fz_N": float(sigma_F[2]),
        "sigma_Tx_Nm": float(sigma_F[3]), "sigma_Ty_Nm": float(sigma_F[4]), "sigma_Tz_Nm": float(sigma_F[5]),
        "mean_F": np.mean(F_est, axis=0).tolist(),
        "W_condition": float(np.linalg.cond(W)), "reg_used": float(reg),
    }


def asymmetric_poles(n: int = 8) -> List[int]:
    return [1, 1, -1, 1, -1, -1, 1, -1][:n]


def main():
    p_flex, mag, drv = FlexureParams(), MagnetParams(), DRV5055Params()
    poles = asymmetric_poles(8)
    if p_flex.E_Pa > 10e6:
        print("WARNING: E > 10 MPa → flexure too stiff; noise floor will be >>1 N")

    Kz, Kt, Ks, Ktz = K_compression(p_flex), K_tilting(p_flex), K_shear(p_flex), K_torsion(p_flex)
    print("=" * 70)
    print("HALL RING 6-DOF F/T SIMULATION")
    print("=" * 70)
    print(f"Flexure: Ro={p_flex.Ro_m*1e3:.0f}mm Ri={p_flex.Ri_m*1e3:.1f}mm h={p_flex.h_m*1e3:.1f}mm E={p_flex.E_Pa/1e6:.1f}MPa")
    print(f"K_z={Kz/1e6:.2f} MN/m  K_θ={Kt:.1f} Nm/rad  K_shear={Ks/1e6:.2f} MN/m")
    print(f"Magnet m={mag.m_A_m2*1e6:.0f} µA·m²  B0={Bz_dipole_on_axis(mag.m_A_m2, mag.d0_m)*1e3:.2f} mT")

    nf = noise_floor_simulation(p_flex, mag, drv, poles)
    print(f"\nNoise floor: Fx={nf['sigma_Fx_N']:.4f} Fy={nf['sigma_Fy_N']:.4f} Fz={nf['sigma_Fz_N']:.4f} N")
    print(f"  Tx={nf['sigma_Tx_Nm']*1e3:.2f} Ty={nf['sigma_Ty_Nm']*1e3:.2f} Tz={nf['sigma_Tz_Nm']*1e3:.2f} mNm")

    out = {
        "flexure": {"Ro_mm": 25, "Ri_mm": 7.5, "h_mm": 1, "Kz_MN_m": Kz/1e6, "K_theta_Nm_rad": Kt, "K_shear_MN_m": Ks/1e6},
        "magnet": {"m_uAm2": mag.m_A_m2*1e6, "d0_mm": 1},
        "noise_floor": nf,
    }
    path = os.path.join(os.path.dirname(__file__), "simulation_results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved: {path}")


if __name__ == "__main__":
    main()
