import xml.etree.ElementTree as ET
from datetime import datetime
import pandas as pd
import re

def normaliser_artnr(artnr: str) -> str:
    # Fjern ledende nuller og mellomrom, behold andre tegn
    return re.sub(r"\s+", "", artnr).lstrip("0")

def indent(elem, level=0):
    # Hjelpefunksjon for pen XML med innrykk
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for e in elem:
            indent(e, level + 1)
        if not e.tail or not e.tail.strip():
            e.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i

def generer_xml(parsed, excel_path, output_path):
    df = pd.read_excel(excel_path)
    innkjopsnr = parsed["rekvnr"]

    # Filtrer Excel på korrekt innkjøpsordre
    df_ordrenr = df[df["OneMedBestNr"] == int(innkjopsnr)]

    root = ET.Element("BH_BP_UPDATE")
    ET.SubElement(root, "OneMedSiteID").text = "40"
    ET.SubElement(root, "OneMedBestNr").text = innkjopsnr
    one_med_ftg_nr = str(df_ordrenr.iloc[0]["OneMedFtgNr"]) if not df_ordrenr.empty else ""
    ET.SubElement(root, "OneMedFtgNr").text = one_med_ftg_nr
    ET.SubElement(root, "OneMedBestOEDatum").text = datetime.now().strftime("%Y-%m-%d")
    ET.SubElement(root, "OneMedBestOESign").text = "1bot"
    ET.SubElement(root, "OneMedBestStatKod").text = "25"
    ET.SubElement(root, "OneMedLevOrderNr").text = parsed.get("ordrenummer", innkjopsnr)

    rows = ET.SubElement(root, "Rows")

    for artikkel in parsed["artikler"]:
        artnr_pdf = normaliser_artnr(artikkel["artikkel"])

        # Finn match i Excel
        df_match = df_ordrenr[df_ordrenr["artnrlev"].apply(lambda x: normaliser_artnr(str(x)) == artnr_pdf)]

        if df_match.empty:
            # Hvis artikkel ikke finnes i Excel, hopp over denne linjen
            continue

        rad = df_match.iloc[0]

        # Bruk dato fra parser, fallback til dagens dato
        levdato = artikkel.get("dato")
        if not levdato:
            levdato = datetime.now().strftime("%Y-%m-%d")

        row_elem = ET.SubElement(rows, "OneMedPurchaseRows")
        ET.SubElement(row_elem, "OneMedBestRadNr").text = str(rad["OneMedBestRadNr"])
        ET.SubElement(row_elem, "OneMedArtNr").text = str(rad["OneMedArtNr"])
        ET.SubElement(row_elem, "OneMedBestRestNr").text = "0"
        ET.SubElement(row_elem, "OneMedBestBerLevDat").text = levdato
        ET.SubElement(row_elem, "OneMedOrpRadText").text = "1bot: OK"
        ET.SubElement(row_elem, "OneMedBestStatKod").text = "25"

    indent(root)
    tree = ET.ElementTree(root)
    tree.write(output_path, encoding="utf-8", xml_declaration=True)
