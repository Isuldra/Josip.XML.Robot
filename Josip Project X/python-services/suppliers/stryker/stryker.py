import re
import pandas as pd
from datetime import datetime, timedelta

def add_business_days(start_date, business_days):
    current_date = start_date
    added_days = 0
    while added_days < business_days:
        current_date += timedelta(days=1)
        if current_date.weekday() < 5:  # Monday-Friday
            added_days += 1
    return current_date

class StrykerParser:
    def extract_purchase_order_number(self, text):
        # Customer PO: 6 siffer som starter med 5
        match = re.search(r'Customer PO\s*:\s*(5\d{5})', text)
        if match:
            return match.group(1)
        raise ValueError("Could not find Purchase Order Number in PDF")

    def extract_supplier_order_number(self, text):
        # Order Number: 10 siffer som starter med 1
        match = re.search(r'Order Number\s*:\s*(1\d{9})', text)
        if match:
            return match.group(1)
        raise ValueError("Could not find Supplier Order Number in PDF")

    def parse_lines(self, text):
        lines = []
        pattern = re.compile(
            r'(\d+\.\d+)\s+([^\s]+).*?(\d{2}/\d{2}/\d{4})',
            re.DOTALL
        )
        for match in pattern.finditer(text):
            line_no = match.group(1)
            article = match.group(2)
            delivery_date_str = match.group(3)
            try:
                delivery_date = datetime.strptime(delivery_date_str, "%d/%m/%Y")
            except Exception:
                delivery_date = None
            lines.append({
                "line_no": line_no,
                "article": article,
                "delivery_date": delivery_date
            })
        return lines

    def parse(self, pdf_text, excel_path):
        purchase_order_number = self.extract_purchase_order_number(pdf_text)
        supplier_order_number = self.extract_supplier_order_number(pdf_text)

        df = pd.read_excel(excel_path)
        df_filtered = df[df["OneMedBestNr"] == int(purchase_order_number)]

        if df_filtered.empty:
            raise ValueError(f"No entries found in Excel for PO {purchase_order_number}")

        company_number = df_filtered["OneMedFtgNr"].iloc[0]

        pdf_lines = self.parse_lines(pdf_text)

        artikler = []
        for idx, pdf_line in enumerate(pdf_lines):
            pdf_art = pdf_line["article"].lstrip('0').replace(' ', '')

            def normalize_artnrlev(artnr):
                return str(artnr).lstrip('0').replace(' ', '')

            match_row = None
            for _, row in df_filtered.iterrows():
                if normalize_artnrlev(row["artnrlev"]) == pdf_art:
                    match_row = row
                    break

            if match_row is None:
                artikler.append({
                    "radnr": 10*(idx+1),
                    "OneMedArtNr": pdf_line["article"],
                    "dato": datetime.today().strftime("%Y-%m-%d"),
                    "status": "Not found"
                })
                continue

            delivery_date = pdf_line["delivery_date"]
            if delivery_date:
                adjusted_date = add_business_days(delivery_date, 10).strftime("%Y-%m-%d")
                status = "OK"
            else:
                adjusted_date = datetime.today().strftime("%Y-%m-%d")
                status = "Not found"

            artikler.append({
                "radnr": 10 * int(match_row["OneMedBestRadNr"]),
                "OneMedArtNr": match_row["OneMedArtNr"],
                "dato": adjusted_date,
                "status": status
            })

        return {
            "rekvnr": str(purchase_order_number),
            "ordrenummer": supplier_order_number,
            "firma_nr": str(company_number),
            "artikler": artikler
        }
