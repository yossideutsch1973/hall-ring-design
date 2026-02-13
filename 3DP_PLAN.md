# Hall Ring 6-DOF: 3D Printing Plan

**Design**: Stacked (non-monolithic). PCB + flexure + magnet holder + housing.  
**Printer**: Bambu H2D or equivalent FDM.

---

## Part List & Stack Order

```
        ┌─────────────────────────┐
        │  5. Top plate (load)    │  PLA/PETG
        ├─────────────────────────┤
        │  4. Magnet holder ring  │  PLA/PETG (8× NdFeB 1–1.5mm)
        ├─────────────────────────┤
        │  3. Spacer (1mm gap)    │  PLA/PETG
        ├─────────────────────────┤
        │  2. Flexure disk        │  TPU / cast silicone
        ├─────────────────────────┤
        │  1. PCB base / mount    │  PLA/PETG
        └─────────────────────────┘
              ↑ 8× DRV5055 PCB
```

---

## Part Specifications

| Part | Geometry | Material |
|------|----------|----------|
| Base | OD 52mm ID 14mm, 2–3mm, PCB recess | PETG |
| Spacer | Ring, 1mm h | PETG |
| Flexure | Annular Ro=25 Ri=7.5, h=1mm, 8 holes | TPU or cast silicone |
| Magnet holder | 8 pockets Ø1.5–2mm on 25mm PCD | PETG |
| Top | OD 48mm, 2mm | PETG |

---

## Flexure Options

| Path | Method | E (est.) |
|------|--------|----------|
| A | FDM TPU | 3–10 MPa |
| B | Print mold, cast silicone | 0.5–2 MPa |
| C | Buy 1mm silicone sheet, cut | 0.5–1 MPa |

---

## Magnets

- Size: 1–1.5mm cube or Ø1.5×1.5mm cylinder
- Type: NdFeB N42
- Polarity: [N,N,S,N,S,S,N,S] for slots 0–7

---

## CAD Files to Create

- `hall_ring_base.stl`
- `hall_ring_spacer.stl`
- `hall_ring_flexure.stl`
- `hall_ring_magnet_holder.stl`
- `hall_ring_top.stl`
- `hall_ring_flexure_mold.stl` (Path B)
