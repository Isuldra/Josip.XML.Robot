import re
import os
import pandas as pd
from datetime import datetime
from .generate_xml import generer_xml
from .pdf_reader import les_pdf_med_pdfplumber_eller_pypdf2

class EssityParser:
    def hent_innkjopsnummer(self, pdf_text):
        # finner "Referanse : 545150"
        m = re.search(r'Referanse\s*:\s*(5\d{5})', pdf_text)
        if m: return m.group(1)
        raise ValueError("Fant ikke innkjøpsnr.")

    def hent_ordrenummer(self, pdf_text):
        m = re.search(r'Ordrenummer\s*:\s*(3\d{9})', pdf_text)
        return m.group(1) if m else ""

    def normalize(self, s):
        return re.sub(r'\s+', '', str(s)).lstrip('0')

    def parse(self, pdf_text, excel_path):
        rekvnr = self.hent_innkjopsnummer(pdf_text)
        lev_ordrenr = self.hent_ordrenummer(pdf_text)

        df = pd.read_excel(excel_path)
        df_filtered = df[df["OneMedBestNr"] == int(rekvnr)].copy()
        
        # Hvis ingen rader funnet for dette innkjøpsnummeret, kast feil
        if df_filtered.empty:
            error_msg = f"FEIL: Ingen rader funnet for innkjøpsnummer {rekvnr} i Excel-filen"
            print(f"❌ {error_msg}")
            raise ValueError(error_msg)
        
        df_filtered["artnrlev_norm"] = df_filtered["artnrlev"].apply(self.normalize)

        lines = pdf_text.splitlines()
        artikler = []
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            # finn radnummer/arti på linje "000030 7980"
            m = re.match(r'000(\d{3})\s+([A-Za-z0-9\-/]+)', line)
            if m:
                radnr = int(m.group(1))
                artpdf = self.normalize(m.group(2))
                
                # Initialize variables
                kommentar = ""
                levdato = None
                
                # First, look for delivery date in the current line (Lev.dato column)
                # The date can be in format DD.MM.YYYY or YYYY.MM.DD in the Lev.dato column
                # Pattern 1: "000150 730436 TENA Flex Ultima M 3x20p 960 PCS 30.07.2025 10,22 / 1 PCS 9810,72 25%"
                # Pattern 2: "000010 7911 LIBERO Touch Mini Premature 1920 PCS 2025.08.04 1,54 / 1 PCS 2952,19 25%"
                
                # Try DD.MM.YYYY format first
                dm = re.search(r'(\d{2}\.\d{2}\.\d{4})', line)
                if dm:
                    # Convert DD.MM.YYYY to YYYY-MM-DD
                    date_parts = dm.group(1).split('.')
                    levdato = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                else:
                    # Try YYYY.MM.DD format
                    dm = re.search(r'(\d{4}\.\d{2}\.\d{2})', line)
                    if dm:
                        # Convert YYYY.MM.DD to YYYY-MM-DD
                        date_parts = dm.group(1).split('.')
                        levdato = f"{date_parts[0]}-{date_parts[1]}-{date_parts[2]}"
                
                # If no date found in current line, check next lines for date
                if not levdato:
                    j = i + 1
                    while j < len(lines):
                        ln = lines[j].strip()
                        # Try DD.MM.YYYY format first
                        dm = re.search(r'(\d{2}\.\d{2}\.\d{4})', ln)
                        if dm:
                            # Convert DD.MM.YYYY to YYYY-MM-DD
                            date_parts = dm.group(1).split('.')
                            levdato = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                            break
                        else:
                            # Try YYYY.MM.DD format
                            dm = re.search(r'(\d{4}\.\d{2}\.\d{2})', ln)
                            if dm:
                                # Convert YYYY.MM.DD to YYYY-MM-DD
                                date_parts = dm.group(1).split('.')
                                levdato = f"{date_parts[0]}-{date_parts[1]}-{date_parts[2]}"
                                break
                        
                        # Stop if we find a line that looks like a new product
                        if re.match(r'^\d+\s+\d+', ln):  # Line starts with numbers
                            break
                        j += 1
                
                # Now look for special comments (only if no date found or special cases)
                if not levdato:
                    # Check for "Restet vare blir levert" comments
                    if "Restet vare blir levert" in line:
                        kommentar = "Restet vare blir levert så snart den er på lager igjen"
                    
                    # Check for "Forventet leveringsdato" comments
                    elif "Forventet leveringsdato" in line:
                        if "for restordre" in line:
                            kommentar = "Forventet leveringsdato for restordre"
                            # Extract date range if present (try both formats)
                            date_range = re.search(r'(\d{2}\.\d{2}\.\d{4})\s*-\s*(\d{2}\.\d{2}\.\d{4})', line)
                            if date_range:
                                kommentar += f" {date_range.group(1)} - {date_range.group(2)}"
                                # Convert end date to YYYY-MM-DD
                                end_date_parts = date_range.group(2).split('.')
                                levdato = f"{end_date_parts[2]}-{end_date_parts[1]}-{end_date_parts[0]}"
                            else:
                                # Try YYYY.MM.DD format
                                date_range = re.search(r'(\d{4}\.\d{2}\.\d{2})\s*-\s*(\d{4}\.\d{2}\.\d{2})', line)
                                if date_range:
                                    kommentar += f" {date_range.group(1)} - {date_range.group(2)}"
                                    # Convert end date to YYYY-MM-DD
                                    end_date_parts = date_range.group(2).split('.')
                                    levdato = f"{end_date_parts[0]}-{end_date_parts[1]}-{end_date_parts[2]}"
                        else:
                            kommentar = "Forventet leveringsdato"
                    
                    # If still no date, check next lines for comments
                    if not kommentar and not levdato:
                        j = i + 1
                        while j < len(lines):
                            ln = lines[j].strip()
                            
                            # Check for "Forventet leveringsdato" in next lines
                            if "Forventet leveringsdato" in ln:
                                kommentar += ln
                                # Look for continuation on next lines (up to 6 lines)
                                for j2 in range(j+1, min(j+7, len(lines))):
                                    next_line = lines[j2].strip()
                                    if next_line:  # Skip empty lines
                                        kommentar += " " + next_line
                                        # Stop if we find a line that looks like a new product
                                        if re.match(r'^\d+\s+\d+', next_line):  # Line starts with numbers
                                            break
                                break
                            
                            # Handle "Restet vare blir levert" comments that continue on next line
                            if ln.startswith("Restet vare blir levert"):
                                kommentar += ln
                                # Look for continuation on next line
                                j+=1
                                if j < len(lines):
                                    next_line = lines[j].strip()
                                    if "igjen" in next_line:
                                        kommentar += " " + next_line
                                break
                            
                            # bekreftet/dellevering
                            if ln.startswith("Bekræftet antal"):
                                kommentar += ln
                                # Look for continuation on next lines (up to 6 lines)
                                for j2 in range(j+1, min(j+7, len(lines))):
                                    next_line = lines[j2].strip()
                                    if next_line:  # Skip empty lines
                                        kommentar += " " + next_line
                                        # Stop if we find a line that looks like a new product
                                        if re.match(r'^\d+\s+\d+', next_line):  # Line starts with numbers
                                            break
                                break
                            
                            # If we find a date, store it but continue scanning for comments
                            # Try DD.MM.YYYY format first
                            dm = re.search(r'(\d{2}\.\d{2}\.\d{4})', ln)
                            if dm:
                                # Convert DD.MM.YYYY to YYYY-MM-DD
                                date_parts = dm.group(1).split('.')
                                levdato = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                                # Continue scanning for additional comments after the date
                                j += 1
                                continue
                            else:
                                # Try YYYY.MM.DD format
                                dm = re.search(r'(\d{4}\.\d{2}\.\d{2})', ln)
                                if dm:
                                    # Convert YYYY.MM.DD to YYYY-MM-DD
                                    date_parts = dm.group(1).split('.')
                                    levdato = f"{date_parts[0]}-{date_parts[1]}-{date_parts[2]}"
                                    # Continue scanning for additional comments after the date
                                    j += 1
                                    continue
                            
                            # Check for product descriptions/comments (non-date, non-number lines)
                            if ln and not re.match(r'^\d', ln) and not dm:
                                kommentar += ln + " "
                                j += 1
                                continue
                            
                            # line that begins with a number but not any of above → stop
                            # But allow lines that contain product descriptions with numbers
                            if re.match(r'^\d', ln) and not re.search(r'[A-Za-z]', ln):
                                break
                            
                            # description continuation = comment
                            if ln:
                                kommentar += ln + " "
                            j += 1
                
                # If no comment found in current line, check next lines
                if not kommentar and not levdato:
                    j = i + 1
                    while j < len(lines):
                        ln = lines[j].strip()
                        # dato i format YYYY.MM.DD
                        dm = re.search(r'(\d{4}\.\d{2}\.\d{2})', ln)
                        
                        # forventet periode "Forventet leveringsdato..." (may be part of longer comment)
                        if "Forventet leveringsdato" in ln:
                            kommentar += ln
                            # Look for continuation on next lines (up to 6 lines)
                            for j2 in range(j+1, min(j+7, len(lines))):
                                next_line = lines[j2].strip()
                                if next_line:  # Skip empty lines
                                    kommentar += " " + next_line
                                    # Stop if we find a line that looks like a new product
                                    if re.match(r'^\d+\s+\d+', next_line):  # Line starts with numbers
                                        break
                            break
                        
                        # Handle comments that contain "Forventet leveringsdato" but don't start with it
                        # (like "6x30stk (dellevering)Forventet leveringsdato for")
                        if "Forventet leveringsdato" in ln and not ln.startswith("Forventet leveringsdato"):
                            kommentar += ln
                            # Look for continuation on next lines (up to 6 lines)
                            for j2 in range(j+1, min(j+7, len(lines))):
                                next_line = lines[j2].strip()
                                if next_line:  # Skip empty lines
                                    kommentar += " " + next_line
                                    # Stop if we find a line that looks like a new product
                                    if re.match(r'^\d+\s+\d+', next_line):  # Line starts with numbers
                                        break
                            break
                        
                        # Handle "Restet vare blir levert" comments that continue on next line
                        if ln.startswith("Restet vare blir levert"):
                            kommentar += ln
                            # Look for continuation on next line
                            j+=1
                            if j < len(lines):
                                next_line = lines[j].strip()
                                if "igjen" in next_line:
                                    kommentar += " " + next_line
                            break
                        
                        # bekreftet/dellevering
                        if ln.startswith("Bekræftet antal"):
                            kommentar += ln
                            # Look for continuation on next lines (up to 6 lines)
                            for j2 in range(j+1, min(j+7, len(lines))):
                                next_line = lines[j2].strip()
                                if next_line:  # Skip empty lines
                                    kommentar += " " + next_line
                                    # Stop if we find a line that looks like a new product
                                    if re.match(r'^\d+\s+\d+', next_line):  # Line starts with numbers
                                        break
                            break
                        
                        # If we find a date, store it but continue scanning for comments
                        if dm:
                            levdato = dm.group(1).replace('.', '-')
                            # Continue scanning for additional comments after the date
                            j += 1
                            continue
                        
                        # Check for product descriptions/comments (non-date, non-number lines)
                        if ln and not re.match(r'^\d', ln) and not dm:
                            kommentar += ln + " "
                            j += 1
                            continue
                        
                        # line that begins with a number but not any of above → stop
                        # But allow lines that contain product descriptions with numbers
                        if re.match(r'^\d', ln) and not re.search(r'[A-Za-z]', ln):
                            break
                        
                        # description continuation = comment
                        if ln:
                            kommentar += ln + " "
                        j += 1
                else:
                    # If we found comment or date in current line, move to next line
                    j = i + 1
                

                
                # Special handling for "Bekræftet antal" comments that contain "Forventet leveringsdato"
                if "Bekræftet antal" in kommentar and "Forventet leveringsdato" in kommentar and "for restordre" in kommentar:
                    # Extract date range from the full comment
                    date_range = re.search(r'(\d{4}\.\d{2}\.\d{2})\s*-\s*(\d{4}\.\d{2}\.\d{2})', kommentar)
                    if date_range:
                        start_date = date_range.group(1)
                        end_date = date_range.group(2)
                        # Use the LATEST date (not the earliest)
                        levdato = end_date.replace('.', '-')  # Use end date
                
                # Special handling for comments that contain "Forventet leveringsdato" but "for restordre" is in next lines
                elif "Forventet leveringsdato" in kommentar and "for restordre" not in kommentar:
                    # Look for "restordre" in the next few lines (up to 6 lines)
                    found_restordre = False
                    for k in range(i+1, min(i+7, len(lines))):
                        next_line = lines[k].strip()
                        if "restordre" in next_line:
                            found_restordre = True
                            break
                    
                    # If we found "for restordre", update the comment
                    if found_restordre:
                        kommentar = "Forventet leveringsdato for restordre"
                        # Extract date range from the next few lines
                        for k in range(i+1, min(i+7, len(lines))):
                            next_line = lines[k].strip()
                            date_start = re.search(r'(\d{4}\.\d{2}\.\d{2})', next_line)
                            if date_start:
                                start_date = date_start.group(1)
                                # Look for end date on next line
                                if k+1 < len(lines):
                                    next_next_line = lines[k+1].strip()
                                    date_end = re.search(r'(\d{4}\.\d{2}\.\d{2})', next_next_line)
                                    if date_end:
                                        end_date = date_end.group(1)
                                        kommentar += f" {start_date} - {end_date}"
                                        # Use the LATEST date (not the earliest)
                                        levdato = end_date.replace('.', '-')  # Use end date
                                        break
                    

                
                # Handle multi-line "Restet vare blir levert" comments
                elif "Restet vare blir levert" in kommentar and "igjen" not in kommentar:
                    # Look for "igjen" in the next few lines to complete the comment
                    for k in range(i+1, min(i+3, len(lines))):
                        next_line = lines[k].strip()
                        if "igjen" in next_line:
                            kommentar = "Restet vare blir levert så snart den er på lager igjen"
                            break

                # Determine status based on what we found
                if levdato:
                    status = "OK"
                elif kommentar:
                    status = kommentar.strip()
                    # extract latest date if it's a period (try both formats)
                    dates = re.findall(r'(\d{2}\.\d{2}\.\d{4})', kommentar)
                    if dates:
                        # Convert DD.MM.YYYY to YYYY-MM-DD for comparison
                        latest_date = max(dates, key=lambda x: (int(x.split('.')[2]), int(x.split('.')[1]), int(x.split('.')[0])))
                        date_parts = latest_date.split('.')
                        levdato = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                    else:
                        # Try YYYY.MM.DD format
                        dates = re.findall(r'(\d{4}\.\d{2}\.\d{2})', kommentar)
                        if dates:
                            # Convert YYYY.MM.DD to YYYY-MM-DD for comparison
                            latest_date = max(dates, key=lambda x: (int(x.split('.')[0]), int(x.split('.')[1]), int(x.split('.')[2])))
                            date_parts = latest_date.split('.')
                            levdato = f"{date_parts[0]}-{date_parts[1]}-{date_parts[2]}"
                else:
                    status = "Not found"
                

                


                if not levdato:
                    levdato = datetime.today().strftime("%Y-%m-%d")

                # lookup OneMedArtNr
                dfm = df_filtered[df_filtered["artnrlev_norm"] == artpdf]
                if dfm.empty:
                    # Hvis artikkel ikke finnes i Excel, kast feil
                    error_msg = f"FEIL: Artikkel {artpdf} ikke funnet i Excel for innkjøpsnummer {rekvnr}"
                    print(f"❌ {error_msg}")
                    raise ValueError(error_msg)
                else:
                    om_artnr = str(dfm.iloc[0]["OneMedArtNr"])

                artikler.append({
                    "radnr": radnr,
                    "OneMedArtNr": om_artnr,
                    "dato": levdato,
                    "status": status
                })
                i = j
            else:
                i += 1

        return {
            "rekvnr": rekvnr,
            "ordrenummer": lev_ordrenr,
            "firma_nr": str(df_filtered.iloc[0]["OneMedFtgNr"]),
            "artikler": artikler
        }

def process_order_confirmation(pdf_path, excel_path):
    pdf_text = les_pdf_med_pdfplumber_eller_pypdf2(pdf_path)
    parser = EssityParser()
    parsed = parser.parse(pdf_text, excel_path)

    output_dir = os.path.join(os.path.dirname(pdf_path), "output")
    os.makedirs(output_dir, exist_ok=True)
    fname = f"{parsed['rekvnr']}_essity.xml"
    out_path = os.path.join(output_dir, fname)

    generer_xml(parsed, excel_path, out_path)
    print(f"✅ XML generert: {out_path}")
