"""The list of 600 as an Excel file for the supervisor: python make_list_xlsx.py <ideal_list.tsv> <out.xlsx>.

Sheet 'Lijst': one row per molecule, grouped by kind and the cheaper first, with a column saying whether the DFT
calculation exists and filter columns for N, O, P and S.
Sheet 'Per soort': counts and core-hours per kind as formulas over the list. Sheet 'Toelichting': what the columns mean."""
import csv
import os
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from rdkit import Chem, RDLogger
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

RDLogger.DisableLog("rdApp.*")
KINDS = {   # the list's classes in the order and words of the one-page proposal
    "aromatic hydrocarbon": "onvertakte PAK", "hydrocarbon with side group": "koolwaterstof met zijgroep",
    "nitrogen in ring": "stikstof in de ring", "nitrogen side group": "stikstof in een zijgroep",
    "carbonyl: aldehyde": "carbonyl: aldehyde", "carbonyl: ketone": "carbonyl: keton", "carbonyl: ring ketone": "carbonyl: ringketon",
    "carbonyl: quinone": "carbonyl: chinon", "carbonyl: other": "carbonyl: overig",
    "oxygen in ring": "zuurstof in de ring", "oxygen side group": "zuurstof in een zijgroep",
    "sulfur in ring": "zwavel in de ring", "sulfur side group": "zwavel in een zijgroep",
    "phosphorus in ring": "fosfor in de ring", "phosphorus side group": "fosfor in een zijgroep"}
HEADERS = ["Soort", "Naam", "Formule", "SMILES", "Atomen", "Basisfuncties (cc-pVDZ)", "Geschatte rekentijd (core-uren)", "Status",
           "DFT aanwezig", "heeft N", "heeft O", "heeft P", "heeft S"]
WIDTHS = [30, 34, 14, 44, 10, 16, 18, 28, 12, 10, 10, 10, 10]
HAVE, TO_MAKE = "hebben we of wordt gemaakt", "te maken"
DFT_STATES = {"have or making": "ja", "done": "ja", "pending": "nee", "not in corpus": "nee"}
FONT, BOLD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
HEAD_FILL = PatternFill("solid", start_color="D9E1F2")
NOTES = [
    ("Wat dit is", "De voorgestelde lijst van 600 aromatische moleculen voor een CCSD(T)-referentie-Hessiaan (stand 29 november 2026)."),
    ("Soort", "De indeling van het voorstel: welk heteroatoom, in de ring of in een zijgroep; carbonylen apart."),
    ("Naam", "Ongeveer 110 moleculen hebben hun gangbare naam. De overige heten naar hun opbouw (bijvoorbeeld 'quinoline+OH'); "
             "waar de groep zit, staat in de SMILES-kolom."),
    ("SMILES", "De structuur als tekst; te plakken in een tekenprogramma."),
    ("Atomen", "Aantal atomen, waterstof meegeteld."),
    ("Basisfuncties (cc-pVDZ)", "De maat voor de rekentijd van CCSD(T)."),
    ("Geschatte rekentijd (core-uren)", "Een schatting voor CCSD(T)/cc-pVDZ plus de MP2-basissetstap naar ano-pVQZ. Bij acht gemeten "
                                        "moleculen lag de werkelijke tijd tussen 0,7 en 1,6 keer de schatting."),
    ("Status", f"'{HAVE}': de referentie bestaat of wordt nu berekend. '{TO_MAKE}': onderdeel van de aanvraag."),
    ("DFT aanwezig", "ja: de geometrie en de B3LYP- en ωB97X-Hessiaan van het molecuul zijn berekend. nee: die "
                     "berekening moet nog gebeuren."),
    ("heeft N, O, P, S", "ja of nee, om op te filteren. Een molecuul kan meer dan één heteroatoom hebben."),
    ("Per soort", "Het tweede tabblad telt de lijst per soort; de getallen zijn formules over het eerste tabblad."),
]


def rows_of(path: Path) -> list[list]:
    with open(path, newline="", encoding="utf-8") as fh:
        records = list(csv.DictReader(fh, delimiter="\t"))
    unknown = sorted({r["class"] for r in records} - set(KINDS))
    if unknown:
        raise SystemExit(f"classes without a Dutch name: {unknown}")
    strange = sorted({r["state"] for r in records} - set(DFT_STATES))
    if strange:
        raise SystemExit(f"states this script does not know: {strange}")
    order = {kind: i for i, kind in enumerate(KINDS)}
    records.sort(key=lambda r: (order[r["class"]], float(r["core_hours"])))
    out = []
    for r in records:
        mol = Chem.MolFromSmiles(r["smiles"])
        if mol is None:
            raise SystemExit(f"unreadable SMILES for {r['name']}: {r['smiles']}")
        elements = {a.GetSymbol() for a in mol.GetAtoms()}
        out.append([KINDS[r["class"]], r["name"], CalcMolFormula(mol), r["smiles"], int(r["atoms"]), int(r["ccpvdz_functions"]),
                    round(float(r["core_hours"])), HAVE if r["state"] == "have or making" else TO_MAKE, DFT_STATES[r["state"]],
                    *("ja" if e in elements else "nee" for e in "NOPS")])
    return out


def style_header(sheet, n_columns: int) -> None:
    for c in range(1, n_columns + 1):
        cell = sheet.cell(row=1, column=c)
        cell.font, cell.fill, cell.alignment = BOLD, HEAD_FILL, Alignment(wrap_text=True, vertical="top")
    sheet.freeze_panes = "A2"


def build(rows: list[list], out: Path) -> None:
    book = Workbook()
    lijst = book.active
    lijst.title = "Lijst"
    lijst.append(HEADERS)
    for row in rows:
        lijst.append(row)
    last = len(rows) + 1
    for line in lijst.iter_rows(min_row=2, max_row=last):
        for cell in line:
            cell.font = FONT
        line[6].number_format = "#,##0"
    for i, width in enumerate(WIDTHS, start=1):
        lijst.column_dimensions[get_column_letter(i)].width = width
    style_header(lijst, len(HEADERS))
    lijst.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{last}"

    soort = book.create_sheet("Per soort")
    soort.append(["Soort", "Aantal", "Waarvan te maken", "Geschatte rekentijd te maken (core-uren)", "Nog zonder DFT"])
    kinds = list(dict.fromkeys(r[0] for r in rows))
    for i, kind in enumerate(kinds, start=2):
        soort.append([kind, f"=COUNTIF(Lijst!$A$2:$A${last},A{i})", f'=COUNTIFS(Lijst!$A$2:$A${last},A{i},Lijst!$H$2:$H${last},"{TO_MAKE}")',
                      f'=SUMIFS(Lijst!$G$2:$G${last},Lijst!$A$2:$A${last},A{i},Lijst!$H$2:$H${last},"{TO_MAKE}")',
                      f'=COUNTIFS(Lijst!$A$2:$A${last},A{i},Lijst!$I$2:$I${last},"nee")'])
    end = len(kinds) + 1
    soort.append(["Totaal", f"=SUM(B2:B{end})", f"=SUM(C2:C{end})", f"=SUM(D2:D{end})", f"=SUM(E2:E{end})"])
    for line in soort.iter_rows(min_row=2, max_row=end + 1):
        for cell in line:
            cell.font = BOLD if line[0].row == end + 1 else FONT
        line[3].number_format = "#,##0"
    for column, width in zip("ABCDE", (30, 10, 18, 26, 16), strict=True):
        soort.column_dimensions[column].width = width
    style_header(soort, 5)

    uitleg = book.create_sheet("Toelichting")
    uitleg.append(["Onderdeel", "Toelichting"])
    for name, text in NOTES:
        uitleg.append([name, text])
    for line in uitleg.iter_rows(min_row=2, max_row=len(NOTES) + 1):
        line[0].font, line[1].font = BOLD, FONT
        line[1].alignment = Alignment(wrap_text=True, vertical="top")
        line[0].alignment = Alignment(vertical="top")
    uitleg.column_dimensions["A"].width, uitleg.column_dimensions["B"].width = 32, 110
    style_header(uitleg, 2)

    book.calculation.fullCalcOnLoad = True      # the counts are formulas without cached values: Excel computes them on opening
    tmp = out.with_name(out.stem + ".tmp.xlsx")
    book.save(tmp)
    os.replace(tmp, out)


if __name__ == "__main__":
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    data = rows_of(source)
    build(data, target)
    to_make = [r for r in data if r[7] == TO_MAKE]
    print(f"{len(data)} rows, {len(to_make)} to make, {sum(r[6] for r in to_make):,} core-hours to make; "
          + ", ".join(f"{e}: {sum(r[9 + i] == 'ja' for r in data)}" for i, e in enumerate("NOPS"))
          + f"; without DFT: {sum(r[8] == 'nee' for r in data)}")
