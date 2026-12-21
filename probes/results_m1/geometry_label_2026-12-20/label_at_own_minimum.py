"""TASKS 310, 20 Dec 2026: what a label at the reference's own minimum means for a network that reads the lower level's geometry.

Read from the 18 molecules of the geometry-term check (31 Oct 2026; ωB97X/6-31G* Hessians at B3LYP's minimum x0 and at ωB97X's own
minimum x_T, `probes/results_m1/geometry_term_2026-10-31/runs/*/geometry_term_run.npz`). No quantum chemistry is run here.

Per molecule:
- shift: ω[H_T at x_T] minus ω[H_0 at x0], modes paired by overlap — how far today's label (the higher Hessian at the lower geometry)
  is from the reference at its own minimum;
- transport: ω[H_T carried to x0] minus ω[H_T at x_T] — the error of the proposed label, the reference's Cartesian Hessian turned
  onto the lower geometry by the mass-weighted best fit and used there with x0's own translations and rotations;
- the Newton steps the minimum took from x0 on the held Hessian, and the largest atom displacement.

    python label_at_own_minimum.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[2]
sys.path.insert(0, str(PLAN / "src"))
from dpir.qff import HARTREE_CM, atomic_masses_me, translation_rotation_projector  # noqa: E402

RUNS = PLAN / "probes/results_m1/geometry_term_2026-10-31/runs"
BOHR_ANGSTROM = 0.529177210903
WINDOWS = (("below 1000", 0.0, 1000.0), ("1000-1900", 1000.0, 1900.0), ("1900-2700", 1900.0, 2700.0), ("X-H stretch", 2700.0, 1e9))


def modes(hessian: np.ndarray, masses: np.ndarray, coords: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The 3N-6 signed harmonic wavenumbers and mass-weighted modes of a Hessian, translations and rotations taken at `coords`."""
    inverse_root = np.repeat(1.0 / np.sqrt(masses), 3)
    projector = translation_rotation_projector(coords, masses)
    values, vectors = np.linalg.eigh(projector @ (inverse_root[:, None] * hessian * inverse_root[None, :]) @ projector)
    internal = np.linalg.norm(projector @ vectors, axis=0) > 0.5
    if internal.sum() != len(masses) * 3 - 6:
        raise SystemExit(f"{internal.sum()} internal modes, expected {len(masses) * 3 - 6}")
    values = values[internal]
    return np.sign(values) * np.sqrt(np.abs(values)) * HARTREE_CM, vectors[:, internal]


def best_fit_rotation(moving: np.ndarray, fixed: np.ndarray, masses: np.ndarray) -> np.ndarray:
    """The rotation that carries `moving` onto `fixed` (both about their centres of mass), mass-weighted least squares."""
    def centred(x: np.ndarray) -> np.ndarray:
        return x - (masses[:, None] * x).sum(0) / masses.sum()
    u, _, vt = np.linalg.svd((masses[:, None] * centred(moving)).T @ centred(fixed))
    sign = np.sign(np.linalg.det(u @ vt))
    return (u @ np.diag([1.0, 1.0, sign]) @ vt).T


def carried(hessian: np.ndarray, rotation: np.ndarray) -> np.ndarray:
    """A Cartesian Hessian in the frame turned by `rotation` (every atom's 3×3 blocks)."""
    block = np.kron(np.eye(len(hessian) // 3), rotation)
    return block @ hessian @ block.T


def molecule(run_file: Path) -> dict:
    with np.load(run_file, allow_pickle=False) as r:
        symbols = [str(s) for s in r["symbols"]]
        x0, x_t, h0, h_t = r["x0"].reshape(-1, 3), r["x_t"].reshape(-1, 3), r["H0"], r["H_t"]
        steps = int(r["newton_steps"])
        refreshes = int(r["hessian_refreshes"]) if "hessian_refreshes" in r.files else 0   # runs from before the refresh existed
    masses = atomic_masses_me(symbols)
    w0, q0 = modes(h0, masses, x0)
    w_t, q_t = modes(h_t, masses, x_t)
    rotation = best_fit_rotation(x_t, x0, masses)
    w_carried, _ = modes(carried(h_t, rotation), masses, x0)
    rows, cols = linear_sum_assignment(-((q0.T @ carried_modes(q_t, rotation)) ** 2))
    shift = w_t[cols] - w0[rows]
    real = (w0[rows] > 0) & (w_t[cols] > 0)
    turned = float(np.degrees(np.arccos(np.clip((np.trace(rotation) - 1) / 2, -1, 1))))
    moved = np.linalg.norm(x_t @ rotation.T - (x_t @ rotation.T).mean(0) + x0.mean(0) - x0, axis=1).max() * BOHR_ANGSTROM
    return {"id": run_file.parent.name, "atoms": len(symbols), "w0": w0[rows][real], "shift": shift[real],
            "transport": np.sort(w_carried) - np.sort(w_t), "imaginary_at_own_minimum": int((w_t < 0).sum()),
            "newton_steps": steps, "hessian_refreshes": refreshes, "rotation_deg": turned, "largest_move_angstrom": float(moved)}


def carried_modes(vectors: np.ndarray, rotation: np.ndarray) -> np.ndarray:
    return np.kron(np.eye(len(vectors) // 3), rotation) @ vectors


def rms(values: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(values)))) if len(values) else float("nan")


def main() -> None:
    found = [molecule(p) for p in sorted(RUNS.glob("*/geometry_term_run.npz"))]
    lines = ["| molecule | atoms | rms shift | largest shift | rms transport | largest transport | Newton steps | Hessian refreshes | "
             "largest move (Å) |", "|" + "---|" * 9]
    for m in found:
        lines.append(f"| {m['id']} | {m['atoms']} | {rms(m['shift']):.2f} | {np.abs(m['shift']).max():.2f} | "
                     f"{rms(m['transport']):.4f} | {np.abs(m['transport']).max():.4f} | {m['newton_steps']} | "
                     f"{m['hessian_refreshes']} | {m['largest_move_angstrom']:.4f} |")
    w0, shift = np.concatenate([m["w0"] for m in found]), np.concatenate([m["shift"] for m in found])
    transport = np.concatenate([m["transport"] for m in found])
    lines += ["", "| window (lower level's ω) | modes | rms shift | mean shift | largest shift |", "|---|---|---|---|---|"]
    for name, low, high in WINDOWS:
        inside = (w0 >= low) & (w0 < high)
        lines.append(f"| {name} | {inside.sum()} | {rms(shift[inside]):.2f} | {shift[inside].mean():+.2f} | "
                     f"{np.abs(shift[inside]).max():.2f} |")
    steps = [m["newton_steps"] for m in found]
    head = [f"{len(found)} molecules, {len(shift)} modes real at both geometries "
            f"({sum(m['imaginary_at_own_minimum'] for m in found)} imaginary at the own minimum left out of the shift).",
            f"Shift of the label, own minimum against the lower geometry: rms {rms(shift):.2f} cm-1, largest {np.abs(shift).max():.2f}.",
            f"Transport of the own-minimum Hessian onto the lower geometry: rms {rms(transport):.4f} cm-1, "
            f"largest {np.abs(transport).max():.4f} (all {len(transport)} modes, sorted).",
            f"Newton steps on the held Hessian to max |g| <= 1e-6: {min(steps)} to {max(steps)}, median {int(np.median(steps))}; "
            f"Hessian refreshes in {sum(m['hessian_refreshes'] > 0 for m in found)} molecules.", ""]
    text = "\n".join(head + lines) + "\n"
    record = {"molecules": [{k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in m.items()} for m in found]}
    for name, content in (("label_at_own_minimum.md", text), ("label_at_own_minimum.json", json.dumps(record))):
        temp = HERE / (name + ".partial")
        temp.write_text(content, encoding="utf-8", newline="\n")
        temp.replace(HERE / name)
    print(text)


main()
