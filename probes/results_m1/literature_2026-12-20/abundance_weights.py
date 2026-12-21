"""Element weights relative to carbon from two published tables (TASKS 308 a).

Solar photosphere: Asplund, Amarsi & Grevesse 2021, A&A 653, A141, table 2 (log eps, H = 12).
Interstellar gas: Jenkins 2009, ApJ 700, 1299, table 4 — the adopted reference abundance and the gas-phase
depletion at F* = 0 (least depleted sight lines) and F* = 1 (the zeta Oph kind). Sulfur has no row there.
"""

from __future__ import annotations

SOLAR_LOG_EPS: dict[str, float] = {"C": 8.46, "N": 7.83, "O": 8.69, "S": 7.12, "P": 5.41, "Cl": 5.31, "F": 4.40}

# element: (adopted reference log abundance, [X_gas/H] at F* = 0, [X_gas/H] at F* = 1)
JENKINS: dict[str, tuple[float, float, float]] = {
    "C": (8.46, -0.112, -0.213),
    "N": (7.90, -0.109, -0.109),
    "O": (8.76, -0.010, -0.236),
    "P": (5.54, 0.296, -0.649),
    "Cl": (5.33, 0.442, -0.800),
}


def per_carbon(log_x: float, log_c: float) -> float:
    """Number of atoms of an element per carbon atom."""
    return 10.0 ** (log_x - log_c)


def main() -> None:
    carbon = SOLAR_LOG_EPS["C"]
    print("Solar photosphere (Asplund 2021): atoms per carbon atom, and carbon atoms per atom")
    for element, log_eps in SOLAR_LOG_EPS.items():
        ratio = per_carbon(log_eps, carbon)
        print(f"  {element:2s}  log eps {log_eps:5.2f}   {ratio:9.2e} per C   1 per {1.0 / ratio:8.0f} C")
    print("Interstellar gas (Jenkins 2009): atoms per carbon atom in the gas, and the share out of the gas")
    for column, name in ((1, "F* = 0"), (2, "F* = 1")):
        gas_carbon = JENKINS["C"][0] + JENKINS["C"][column]
        for element, row in JENKINS.items():
            ratio = per_carbon(row[0] + row[column], gas_carbon)
            out_of_gas = 1.0 - 10.0 ** min(row[column], 0.0)
            print(f"  {name}  {element:2s}  {ratio:9.2e} per C   {100.0 * out_of_gas:3.0f} % out of the gas")


if __name__ == "__main__":
    main()
