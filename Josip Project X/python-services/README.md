# Python Services Integration

This directory contains the Python-based document processing system integrated into Josip Project X.

## 📁 Structure

```
python-services/
├── suppliers/           # Supplier-specific parsers
│   ├── essity/         # Essity supplier processing
│   ├── norgesplaster/  # Norgesplaster supplier processing
│   └── stryker/        # Stryker supplier processing
├── core/               # Core processing modules
│   ├── batch_runner.py # Main batch processing
│   ├── parser_loader.py # Dynamic parser loading
│   └── utils.py        # Utility functions
├── data/               # Data storage
│   ├── input/          # Input documents (PDFs, Excel)
│   ├── output/         # Generated XML files
│   └── temp/           # Temporary processing files
├── api/                # FastAPI integration
│   ├── main.py         # API server
│   ├── routes/         # API routes
│   └── models.py       # Data models
└── requirements.txt    # Python dependencies
```

## 🚀 Features

- **PDF Processing**: Extract data from supplier order confirmations
- **Excel Integration**: Process ODBC data from Excel files
- **XML Generation**: Create standardized XML outputs
- **Batch Processing**: Process multiple documents automatically
- **API Integration**: RESTful API for web interface
- **Multi-Supplier Support**: Essity, Norgesplaster, Stryker

## 🔧 Setup

1. **Install Python dependencies:**
   ```bash
   cd python-services
   pip install -r requirements.txt
   ```

2. **Start the Python API server:**
   ```bash
   python api/main.py
   ```

3. **Access the API:**
   - Health check: http://localhost:8000/health
   - Process documents: http://localhost:8000/process
   - List suppliers: http://localhost:8000/suppliers

## 📋 Usage

### Via Web Interface
1. Upload PDF documents to the web interface
2. Select supplier type
3. Process documents automatically
4. Download generated XML files

### Via API
```bash
# Process a single document
curl -X POST http://localhost:8000/process \
  -F "file=@document.pdf" \
  -F "supplier=essity"

# Batch process multiple documents
curl -X POST http://localhost:8000/batch \
  -F "files=@documents.zip" \
  -F "supplier=essity"
```

### Via Command Line
```bash
# Process single document
python core/batch_runner.py --file document.pdf --supplier essity

# Batch process directory
python core/batch_runner.py --directory ./data/input --supplier essity
```

## 🔗 Integration with Main App

The Python services are integrated with the main React/Node.js application:

- **Frontend**: Upload interface in the Projects page
- **Backend**: API proxy to Python services
- **Database**: Store processing results and metadata
- **Real-time**: WebSocket updates for processing status

## 📊 Supported Suppliers

### Essity
- **Input**: PDF order confirmations
- **Output**: XML files
- **Features**: Order number extraction, line item processing

### Norgesplaster
- **Input**: PDF documents
- **Output**: XML files
- **Features**: Custom parsing logic

### Stryker
- **Input**: PDF documents
- **Output**: XML files
- **Features**: Medical device specific processing 