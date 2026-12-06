"""Build headline_recompute.xlsx: the headline number recomputed with spreadsheet formulas.

The six input sheets are copied unchanged from inputs.xlsx in this folder (ids stay text). The sheet `work`
joins them by exact match on dataset_id and computes every quantity with formulas, so that Excel recomputes it
on opening; the sheet `results` holds the nine numbers and the join checks. No external links.

Run: python3 checks_spreadsheet/build_workbook.py
"""
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
SRC = HERE / "inputs.xlsx"
OUT = HERE / "headline_recompute.xlsx"
ARMS = ["B", "A1", "A2", "A3"]


def main():
    src = openpyxl.load_workbook(SRC)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    work = wb.create_sheet("work")
    res = wb.create_sheet("results")
    for ws in src.worksheets:
        dst = wb.create_sheet(ws.title)
        for row in ws.iter_rows(values_only=True):
            dst.append(list(row))
        for cell in dst["A"]:
            cell.number_format = "@"

    truth = src["truth_datasets"]
    ids = [r[0] for r in truth.iter_rows(min_row=2, values_only=True) if r[1] == "measure"]
    n = len(ids)
    last = n + 1

    def look(sheet, col, r):
        return f"=INDEX({sheet}!${col}:${col},MATCH($A{r},{sheet}!$A:$A,0))"

    head = ["dataset_id", "satt", "sd_y"]
    for a in ARMS:
        head += [f"{a}_est", f"{a}_low", f"{a}_high"]
    head += [f"{a}_sq" for a in ARMS] + ["d", "B_covered", "A1_covered"]
    work.append(head)
    # columns: A id, B satt, C sd_y, D-O arms, P-S squares, T d, U-V covered
    est_col = {"B": "D", "A1": "G", "A2": "J", "A3": "M"}
    for i, dsid in enumerate(ids):
        r = i + 2
        row = [dsid, look("truth_datasets", "G", r), look("sd_y", "C", r)]
        for a in ARMS:
            row += [look(f"{a}_satt", c, r) for c in ("B", "C", "D")]
        row += [f"=(({est_col[a]}{r}-$B{r})/$C{r})^2" for a in ARMS]
        row += [f"=P{r}-AVERAGE(Q{r}:S{r})",
                f"=IF(AND(E{r}<=$B{r},$B{r}<=F{r}),1,0)",
                f"=IF(AND(H{r}<=$B{r},$B{r}<=I{r}),1,0)"]
        work.append(row)
        work.cell(r, 1).number_format = "@"

    rng = lambda c: f"work!{c}2:{c}{last}"
    res.append(["Quantity", "Value", "Formula reads"])
    res.append(["Measurement rows", f"=COUNTA({rng('A')})", "ids with split = measure"])
    res.append(["Headline (mean of d)", f"=AVERAGE({rng('T')})", "B squared error minus mean of A1-A3"])
    res.append(["Share where B is more accurate", f"=COUNTIF({rng('T')},\"<0\")/COUNTA({rng('A')})", "d < 0"])
    for a, c in zip(ARMS, "PQRS"):
        res.append([f"RMSE {a}", f"=SQRT(AVERAGE({rng(c)}))", "standardised by sd_y"])
    res.append(["Coverage B", f"=AVERAGE({rng('U')})", "ci_low <= satt <= ci_high"])
    res.append(["Coverage A1", f"=AVERAGE({rng('V')})", "ci_low <= satt <= ci_high"])
    res.append([])
    res.append(["Join check", "Value", "Expected"])
    res.append(["Failed lookups in work", f"=SUMPRODUCT(--ISNA(work!B2:V{last}))", 0])
    for s in ["sd_y"] + [f"{a}_satt" for a in ARMS]:
        res.append([f"Ids of work missing or repeated in {s}",
                    f"=SUMPRODUCT(--(COUNTIF({s}!$A:$A,{rng('A')})<>1))", 0])
    for dsid in ("60e0364376", "6e54736813"):
        res.append([f"{dsid} found in work", f"=COUNTIF({rng('A')},\"{dsid}\")", 1])
    res.column_dimensions["A"].width = 44
    res.column_dimensions["B"].width = 20
    res.column_dimensions["C"].width = 40
    wb.save(OUT)
    print(f"wrote {OUT.name}: {n} measurement rows")


if __name__ == "__main__":
    main()
