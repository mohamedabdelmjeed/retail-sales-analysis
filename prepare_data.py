"""Download the UCI Online Retail II dataset and convert it to CSV.

Source : https://archive.ics.uci.edu/dataset/502/online+retail+ii
Licence: CC BY 4.0 (Creative Commons Attribution 4.0 International)
The raw workbook is ~45 MB, so it is not committed to this repository.
Run:  python prepare_data.py
"""
import io
import os
import urllib.request
import zipfile

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
OUT_DIR = "data"


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    print("downloading", URL)
    with urllib.request.urlopen(URL, timeout=180) as resp:
        blob = resp.read()
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        name = [n for n in zf.namelist() if n.endswith(".xlsx")][0]
        xlsx = zf.read(name)
    book = pd.ExcelFile(io.BytesIO(xlsx), engine="openpyxl")
    for i, sheet in enumerate(book.sheet_names):
        frame = book.parse(sheet)
        path = os.path.join(OUT_DIR, f"retail_{i}.csv")
        frame.to_csv(path, index=False)
        print(sheet, frame.shape, "->", path)


if __name__ == "__main__":
    main()
