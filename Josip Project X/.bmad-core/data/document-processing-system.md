# Document Processing System - Josip Project X

## Overview

This project includes a sophisticated document processing system for supplier order confirmations. The system processes PDF documents from various suppliers and generates standardized XML outputs.

## Architecture

### Core Components

1. **Python Services** (`python-services/`)
   - FastAPI server for document processing
   - Supplier-specific processing modules
   - Batch processing capabilities

2. **Supplier Modules** (`python-services/suppliers/`)
   - **Essity**: Order confirmation processing
   - **Norgesplaster**: Custom document processing
   - **Stryker**: Medical device document processing

3. **Web Interface** (`client/`)
   - React-based upload interface
   - Real-time processing status
   - Download processed results

4. **Backend API** (`server/`)
   - Node.js Express server
   - Project management
   - User management

## Document Processing Flow

### 1. File Upload

- Users upload PDF documents via web interface
- Files are validated and stored in `python-services/data/input/`

### 2. Supplier Detection

- System automatically detects supplier from filename
- Pattern: `{supplier}_{order_number}_DESCRIPTION.pdf`
- Example: `Essity_545186_ESSITY_ORDREBEKREFTELSE.pdf`

### 3. Processing Pipeline

```
PDF Upload → Supplier Detection → Module Import → Processing → XML Output
```

### 4. Output Generation

- Processed documents saved to `python-services/data/output/`
- XML files with standardized format
- Metadata tracking and logging

## Supplier Modules

### Essity Module (`suppliers/essity/`)

- **Files**: `essity.py`, `batch_generate_essity.py`, `generate_xml.py`, `pdf_reader.py`
- **Function**: Process Essity order confirmations
- **Input**: PDF order confirmations
- **Output**: XML files with order data

### Norgesplaster Module (`suppliers/norgesplaster/`)

- **Files**: `norgesplaster.py`, `batch_generate_norgesplaster.py`, `generate_xml.py`
- **Function**: Process Norgesplaster documents
- **Input**: PDF documents
- **Output**: XML files

### Stryker Module (`suppliers/stryker/`)

- **Files**: `stryker.py`, `batch_generate_stryker.py`, `generate_xml.py`
- **Function**: Process Stryker medical device documents
- **Input**: PDF documents
- **Output**: XML files

## API Endpoints

### Document Processing

- `POST /process/single` - Process single document
- `POST /process/batch` - Process multiple documents
- `GET /process/status/{job_id}` - Get processing status
- `GET /process/download/{job_id}` - Download results

### Supplier Management

- `GET /suppliers/` - List available suppliers
- `GET /suppliers/{supplier_type}` - Get supplier info
- `GET /suppliers/{supplier_type}/status` - Check supplier status
- `POST /suppliers/{supplier_type}/test-process` - Test processing

## Integration Points

### 1. Web Interface Integration

- Upload component in React app
- Real-time status updates
- Download processed files

### 2. Database Integration

- Store processing metadata
- Track job status
- User management

### 3. File System

- Input: `python-services/data/input/`
- Output: `python-services/data/output/`
- Examples: `python-services/data/examples/`

## Development Workflow

### Adding New Suppliers

1. Create supplier directory in `python-services/suppliers/{supplier_name}/`
2. Implement required modules:
   - `{supplier_name}.py` - Main processing logic
   - `batch_generate_{supplier_name}.py` - Batch processing
   - `generate_xml.py` - XML generation
3. Update API routes to include new supplier
4. Test with sample documents

### Testing

- Use sample documents in `python-services/data/examples/`
- Test via API endpoints
- Verify XML output format

## BMad Integration

This system is now integrated with BMad's agentic framework:

- **BMad Master**: Overall project coordination
- **Architect**: System design and integration
- **Dev**: Implementation and testing
- **QA**: Quality assurance and validation

## Critical Files

### Core Processing

- `python-services/core/batch_runner.py` - Main processing logic
- `python-services/core/parser_loader.py` - Dynamic module loading

### Supplier Modules

- `python-services/suppliers/essity/` - Essity processing
- `python-services/suppliers/norgesplaster/` - Norgesplaster processing
- `python-services/suppliers/stryker/` - Stryker processing

### API Integration

- `python-services/api/routes/processing.py` - Processing endpoints
- `python-services/api/routes/suppliers.py` - Supplier management

### Web Interface

- `client/src/pages/DocumentProcessing.tsx` - Upload interface
- `client/src/components/Layout.tsx` - Navigation integration

## Environment Setup

### Python Dependencies

```bash
cd python-services
pip3 install -r requirements.txt
```

### Node.js Dependencies

```bash
npm run install:all
```

### Development Servers

```bash
npm run dev  # Start all services
```

## Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Python API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Next Steps for BMad

1. **Analyze existing supplier modules** for optimization opportunities
2. **Enhance error handling** and logging
3. **Improve XML output standardization**
4. **Add more supplier modules** as needed
5. **Implement advanced features** like OCR and machine learning
6. **Optimize performance** for large batch processing
7. **Enhance security** for document handling
8. **Add comprehensive testing** suite
