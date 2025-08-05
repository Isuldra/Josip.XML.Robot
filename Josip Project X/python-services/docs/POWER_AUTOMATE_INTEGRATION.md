# Power Automate Integration Guide

## Oversikt

Dette systemet er designet for å integrere med Power Automate for automatisk prosessering av leverandørdokumenter. Power Automate håndterer navngiving av filer, og batch run velger automatisk riktig leverandørmappe basert på filnavnet.

## Systemarkitektur

```
Power Automate → Navngi filer → Batch Run → Velg leverandørmappe → Prosesser dokument
```

### Leverandørmapperstruktur

```
suppliers/
├── essity/
│   ├── batch_generate_essity.py
│   ├── essity.py
│   └── generate_xml.py
├── norgesplaster/
│   ├── batch_generate_norgesplaster.py
│   ├── generate_xml.py
│   └── norgesplaster.py
└── stryker/
    ├── batch_generate_stryker.py
    ├── generate_xml.py
    └── stryker.py
```

## Filnavnskonvensjoner

Power Automate skal navngi filer i følgende format:

### Essity
- `Essity_Norway_AS_545186 ESSITY ORDREBEKREFTELSE.pdf`
- `Essity_545186 ESSITY ORDREBEKREFTELSE.pdf`

### Norgesplaster
- `Norgesplaster_AS_294353.pdf`
- `Norgesplaster_AS_294640.pdf`

### Stryker
- `Stryker_Norge_NUF_1070200364.pdf`
- `Stryker_NUF_1070200364.pdf`

## Regelsett for Leverandøridentifikasjon

Systemet bruker følgende regler for å identifisere leverandører:

### Email-domener
- **Essity**: @essity.com, @essity.no, @essity.se
- **Norgesplaster**: @norgesplaster.no, @norgesplaster.com
- **Stryker**: @stryker.com, @stryker.no, @stryker.se

### Nøkkelord
- **Essity**: "essity", "ordrebekreftelse", "order confirmation"
- **Norgesplaster**: "norgesplaster", "norges plaster"
- **Stryker**: "stryker", "stryker norge", "stryker norway"

### Filnavnmønstre
- **Essity**: `essity_*.pdf`, `*essity*ordrebekreftelse*.pdf`
- **Norgesplaster**: `norgesplaster_*.pdf`, `*norgesplaster*as*.pdf`
- **Stryker**: `stryker_*.pdf`, `*stryker*norge*.pdf`

## Kommandolinje-bruk

### Prosessere enkeltfil

```bash
python3 power_automate_processor.py --file "path/to/Essity_Norway_AS_545186.pdf" --json
```

### Prosessere mappe

```bash
python3 power_automate_processor.py --directory "path/to/pdf/folder" --create-folders --json
```

### Parametere

- `--file`: Enkelt PDF-fil å prosessere
- `--directory`: Mappe med PDF-filer å prosessere
- `--output-format`: Output-format (xml, json, etc.) - standard: xml
- `--create-folders`: Opprett leverandørspesifikke output-mapper
- `--json`: Output resultater som JSON

## Power Automate Workflow

### 1. Email Trigger
```yaml
Trigger: When a new email arrives
Conditions:
  - Has attachments
  - From specific suppliers
```

### 2. File Processing
```yaml
Action: Run Command
Command: python3 power_automate_processor.py --file "{file_path}" --json
Working Directory: /path/to/python-services/core
```

### 3. Result Handling
```yaml
Action: Parse JSON
Input: Command output
Extract:
  - status
  - supplier_info.name
  - output_file
  - error (if failed)
```

## Output-struktur

### Suksess
```json
{
  "status": "completed",
  "output_file": "Essity_Norway_AS_545186_processed.xml",
  "supplier": "essity",
  "supplier_info": {
    "name": "essity",
    "directory": "/path/to/suppliers/essity",
    "batch_script": "/path/to/suppliers/essity/batch_generate_essity.py",
    "parser_script": "/path/to/suppliers/essity/essity.py"
  },
  "input_file": "Essity_Norway_AS_545186 ESSITY ORDREBEKREFTELSE.pdf",
  "timestamp": "2024-01-15T10:30:00"
}
```

### Feil
```json
{
  "status": "error",
  "error": "Could not identify supplier from filename: unknown_file.pdf",
  "timestamp": "2024-01-15T10:30:00",
  "input_file": "unknown_file.pdf"
}
```

## Feilhåndtering

### Vanlige feil og løsninger

1. **"Could not identify supplier from filename"**
   - Sjekk at filnavnet følger konvensjonen
   - Oppdater regelsettet i `supplier_rules.py` hvis nødvendig

2. **"Batch processing module not found"**
   - Sjekk at leverandørmappen eksisterer
   - Sjekk at `batch_generate_{supplier}.py` eksisterer

3. **"Main function not found"**
   - Sjekk at `main()` funksjonen eksisterer i batch-skriptet

## Testing

### Test regelsystemet
```bash
python3 supplier_rules.py
```

### Test batch prosessering
```bash
python3 batch_runner.py
```

### Test Power Automate integrasjon
```bash
python3 power_automate_processor.py --file "test_file.pdf" --json
```

## Vedlikehold

### Legge til ny leverandør

1. Opprett leverandørmappe: `suppliers/new_supplier/`
2. Legg til batch-skript: `batch_generate_new_supplier.py`
3. Oppdater regelsettet i `supplier_rules.py`
4. Test med `supplier_rules.py`

### Oppdatere regelsettet

Rediger `supplier_rules.py` og legg til nye regler i `_initialize_rules()` metoden.

## Sikkerhet

- Alle filer prosesseres lokalt
- Ingen sensitive data sendes eksternt
- Logging av alle operasjoner
- Feilhåndtering for alle operasjoner 