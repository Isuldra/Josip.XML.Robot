import xml.etree.ElementTree as ET
from datetime import datetime

def generate_xml(parsed, output_path):
    root = ET.Element("BH_BP_UPDATE")

    ET.SubElement(root, "OneMedSiteID").text = "40"
    ET.SubElement(root, "OneMedBestNr").text = parsed["rekvnr"]
    ET.SubElement(root, "OneMedFtgNr").text = str(parsed["firma_nr"])
    ET.SubElement(root, "OneMedBestOEDatum").text = datetime.today().strftime("%Y-%m-%d")
    ET.SubElement(root, "OneMedBestOESign").text = "1bot"
    ET.SubElement(root, "OneMedBestStatKod").text = "25"
    ET.SubElement(root, "OneMedLevOrderNr").text = parsed["ordrenummer"]

    rows = ET.SubElement(root, "Rows")

    line_number = 10
    for artikkel in parsed["artikler"]:
        row = ET.SubElement(rows, "OneMedPurchaseRows")
        ET.SubElement(row, "OneMedBestRadNr").text = str(line_number)
        ET.SubElement(row, "OneMedArtNr").text = artikkel["OneMedArtNr"]
        ET.SubElement(row, "OneMedBestRestNr").text = "0"
        ET.SubElement(row, "OneMedBestBerLevDat").text = artikkel["dato"]
        ET.SubElement(row, "OneMedOrpRadText").text = f"1bot: {artikkel['status']}"
        ET.SubElement(row, "OneMedBestStatKod").text = "25"

        line_number += 10

    # Pretty print XML
    import xml.dom.minidom
    dom = xml.dom.minidom.parseString(ET.tostring(root))
    pretty_xml_as_string = dom.toprettyxml(indent="  ")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(pretty_xml_as_string)
