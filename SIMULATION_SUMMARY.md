# Hall Ring 6-DOF F/T Simulation Summary

**Design**: 8× DRV5055, OD 50mm ID 15mm PCB, 1mm flexure, magnet ring, 1mm gap.

---

## 1. Rigid-Body Deformation

| Param | Value |
|-------|-------|
| Flexure | Annular, Ro=25mm Ri=7.5mm, h=1mm |
| Material | E=0.5 MPa, ν=0.49 (soft silicone/elastomer) |
| Hole fraction | 70% (holes between magnets) |

**Stiffness**: K_z = 0.27 MN/m, K_shear = 0.09 MN/m, K_θ = 23.7 Nm/rad, K_Tz = 30.6 Nm/rad

**Deflection @ 1N Fx, 1N Fz, 0.01Nm Tx/Tz**: Δz -9 to +1.5 µm, Δx 7 to 15 µm

---

## 2. Magnetic Interfacing

| Param | Value |
|-------|-------|
| Magnet | m=1e-4 A·m² (~1.3 mm NdFeB @ 1mm gap) |
| B_z nominal | ~20 mT (within DRV5055 ±21 mT) |
| ΔB / 10 µm gap | 0.61 mT |
| DRV5055 | 100 mV/mT, σ_B ≈ 0.12 mT pp |

---

## 3. Noise Floor (Monte Carlo, regularized)

| Axis | σ | vs Leaders |
|------|---|-----------|
| Fx, Fy | 0.0017 N | ✓ comparable/better (ATI ~0.003 N) |
| Fz | 0.026 N | ✓ comparable (Minebea ~0.03 N) |
| Tx, Ty | 0.46 mNm | — |
| Tz | 23 mNm | Poor |

---

## 4. Run

```bash
python3 hall_ring_simulation.py
```

Output: `simulation_results.json`
