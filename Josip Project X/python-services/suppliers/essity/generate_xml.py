import xml.etree.ElementTree as ET
from datetime import datetime
import xml.dom.minidom

def generer_xml(parsed, excel_path, output_path):
    root = ET.Element("BH_BP_UPDATE")
    ET.SubElement(root, "OneMedSiteID").text = "40"
    ET.SubElement(root, "OneMedBestNr").text = parsed["rekvnr"]
    ET.SubElement(root, "OneMedFtgNr").text = parsed.get("firma_nr", "")
    ET.SubElement(root, "OneMedBestOEDatum").text = datetime.today().strftime("%Y-%m-%d")
    ET.SubElement(root, "OneMedBestOESign").text = "1bot"
    ET.SubElement(root, "OneMedBestStatKod").text = "25"
    ET.SubElement(root, "OneMedLevOrderNr").text = parsed.get("ordrenummer", "")

    rows = ET.SubElement(root, "Rows")
    for art in parsed["artikler"]:
        row = ET.SubElement(rows, "OneMedPurchaseRows")
        ET.SubElement(row, "OneMedBestRadNr").text = str(art["radnr"])
        ET.SubElement(row, "OneMedArtNr").text = art["OneMedArtNr"]
        ET.SubElement(row, "OneMedBestRestNr").text = "0"
        ET.SubElement(row, "OneMedBestBerLevDat").text = art["dato"]
        ET.SubElement(row, "OneMedOrpRadText").text = f"1bot: {art['status']}"
        ET.SubElement(row, "OneMedBestStatKod").text = "25"

    # pretty print
    xml_str = xml.dom.minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(xml_str)
