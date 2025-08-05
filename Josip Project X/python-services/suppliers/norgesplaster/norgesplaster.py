import re
import pandas as pd
from datetime import datetime, timedelta

def add_business_days(start_date, business_days):
    current_date = start_date
    added_days = 0
    while added_days < business_days:
        current_date += timedelta(days=1)
        # Weekday() returns 0 for Monday ... 6 for Sunday
        if current_date.weekday() < 5:  # Only count weekdays
            added_days += 1
    return current_date

class NorgesplasterParser:
    def hent_innkjopsnummer(self, pdf_text):
        # Hent innkjøpsordrenummer (6 siffer som starter med 5)
        match = re.search(r'\b5\d{5}\b', pdf_text)
        if match:
            return match.group(0)
        return None

    def hent_ordrenummer(self, pdf_text):
        # Hent leverandørens ordrenummer (6 siffer etter "Ordrebekreftelse")
        match = re.search(r'Ordrebekreftelse\s+(\d{6})', pdf_text)
        if match:
            return match.group(1)
        return None

    def hent_generell_sendingsdato(self, pdf_text):
        # Hent generell sendingsdato (f.eks. "Sendingsdato 04.07.2025")
        match = re.search(r"Sendingsdato\s+(\d{2}\.\d{2}\.\d{4})", pdf_text)
        if match:
            try:
                return datetime.strptime(match.group(1), "%d.%m.%Y")
            except Exception:
                return None
        return None

    def parse(self, pdf_text, excel_path):
        innkjopsnr = self.hent_innkjopsnummer(pdf_text)
        ordrenr = self.hent_ordrenummer(pdf_text)
        generell_sendingsdato = self.hent_generell_sendingsdato(pdf_text)

        if not innkjopsnr:
            raise ValueError("Finner ikke innkjøpsordrenummer i PDF")

        df = pd.read_excel(excel_path)
        df_ordrenr = df[df["OneMedBestNr"] == int(innkjopsnr)]

        artikler = []
        linjer = pdf_text.split('\n')

        for linje in linjer:
            artnr_match = re.match(r'(\d+)\s', linje)
            if not artnr_match:
                continue
            artnr = artnr_match.group(1)

            # Prøv å hente dato fra linje (enten vanlig eller i parentes)
            dato_match = re.search(r'\((\d{2}\.\d{2}\.\d{4})\)', linje)
            if not dato_match:
                dato_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', linje)

            dato = None
            if dato_match:
                d = dato_match.group(1)
                try:
                    parsed_date = datetime.strptime(d, "%d.%m.%Y")
                    # Legg til 2 virkedager
                    adjusted_date = add_business_days(parsed_date, 2)
                    dato = adjusted_date.strftime("%Y-%m-%d")
                except Exception:
                    dato = None
            elif generell_sendingsdato:
                # Hvis ingen dato på linje, bruk generell sendingsdato + 2 virkedager
                adjusted_date = add_business_days(generell_sendingsdato, 2)
                dato = adjusted_date.strftime("%Y-%m-%d")

            artikler.append({"artikkel": artnr, "dato": dato})

        return {
            "rekvnr": str(innkjopsnr),
            "ordrenummer": ordrenr if ordrenr else innkjopsnr,
            "artikler": artikler
        }
