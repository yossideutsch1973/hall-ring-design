# Hall Ring 6-DOF Magnetic Force/Torque Sensor

**Design**: 8× DRV5055 Hall sensors on PCB ring (OD 50mm, ID 15mm), 1mm soft flexure, magnet ring above, 1mm gap. Stacked (non-monolithic) assembly.

---

## Folder Contents

| File | Description |
|------|-------------|
| `hall_ring_simulation.py` | Rigorous simulation: deformation + magnetic + calibration |
| `simulation_results.json` | Last run output (stiffness, noise floor) |
| `SIMULATION_SUMMARY.md` | Key results, formulas |
| `EXPERT_PANEL_REVIEW.md` | Methodology critique, product verdict |
| `3DP_PLAN.md` | 3D print plan: parts, materials, assembly |
| `MARKET_COMPARISON.md` | Performance & cost vs ATI, Minebea, etc. |

---

## Quick Start

```bash
python3 hall_ring_simulation.py
```

---

## Design Summary

| Metric | Value |
|--------|-------|
| Force res. (Fx/Fy) | 0.0017 N |
| Force res. (Fz) | 0.026 N |
| Torque res. (Tx/Ty) | 0.49 mNm |
| Torque res. (Tz) | 23 mNm (weak) |
| BOM est. | ~$25–50 |
| vs ATI | ~125× cheaper, Fx 3× better |

**Next steps**: See `3DP_PLAN.md` for prototype build.
