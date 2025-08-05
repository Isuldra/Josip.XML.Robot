import { useState, useRef } from 'react'
import { Upload, FileText, Download, AlertCircle, CheckCircle, Clock, Loader } from 'lucide-react'

interface ProcessingJob {
  id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  supplier: string
  input_file: string
  output_file?: string
  error_message?: string
  created_at: string
  completed_at?: string
  processing_time?: number
}

interface Supplier {
  name: string
  type: string
  description: string
  supported_formats: string[]
  output_formats: string[]
  is_active: boolean
}

export function DocumentProcessing() {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [selectedSupplier, setSelectedSupplier] = useState<string>('essity')
  const [isProcessing, setIsProcessing] = useState(false)
  const [jobs, setJobs] = useState<ProcessingJob[]>([])
  const [suppliers, setSuppliers] = useState<Supplier[]>([])
  const [isLoadingSuppliers, setIsLoadingSuppliers] = useState(true)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Load suppliers on component mount
  useState(() => {
    loadSuppliers()
  })

  const loadSuppliers = async () => {
    try {
      const response = await fetch('http://localhost:8000/suppliers/')
      if (response.ok) {
        const data = await response.json()
        setSuppliers(data)
      }
    } catch (error) {
      console.error('Failed to load suppliers:', error)
    } finally {
      setIsLoadingSuppliers(false)
    }
  }

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(event.target.files || [])
    setSelectedFiles(files)
  }

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    const files = Array.from(event.dataTransfer.files)
    setSelectedFiles(files)
  }

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
  }

  const processDocuments = async () => {
    if (selectedFiles.length === 0) return

    setIsProcessing(true)

    try {
      const formData = new FormData()
      selectedFiles.forEach(file => {
        formData.append('files', file)
      })
      formData.append('supplier', selectedSupplier)

      const response = await fetch('http://localhost:8000/process/batch', {
        method: 'POST',
        body: formData,
      })

      if (response.ok) {
        const result = await response.json()
        console.log('Processing started:', result)
        
        // Add a mock job for demonstration
        const newJob: ProcessingJob = {
          id: result.batch_id || Date.now().toString(),
          status: 'processing',
          supplier: selectedSupplier,
          input_file: selectedFiles[0].name,
          created_at: new Date().toISOString(),
        }
        
        setJobs(prev => [newJob, ...prev])
        setSelectedFiles([])
      }
    } catch (error) {
      console.error('Failed to process documents:', error)
    } finally {
      setIsProcessing(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case 'failed':
        return <AlertCircle className="h-5 w-5 text-red-500" />
      case 'processing':
        return <Loader className="h-5 w-5 text-blue-500 animate-spin" />
      default:
        return <Clock className="h-5 w-5 text-yellow-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-50'
      case 'failed':
        return 'text-red-600 bg-red-50'
      case 'processing':
        return 'text-blue-600 bg-blue-50'
      default:
        return 'text-yellow-600 bg-yellow-50'
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Document Processing</h1>
        <p className="mt-2 text-gray-600">
          Upload supplier documents and process them into standardized XML files.
        </p>
      </div>

      {/* Supplier Selection */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Select Supplier</h3>
        {isLoadingSuppliers ? (
          <div className="flex items-center space-x-2">
            <Loader className="h-4 w-4 animate-spin" />
            <span>Loading suppliers...</span>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {suppliers.map((supplier) => (
              <div
                key={supplier.type}
                className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                  selectedSupplier === supplier.type
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => setSelectedSupplier(supplier.type)}
              >
                <h4 className="font-medium text-gray-900">{supplier.name}</h4>
                <p className="text-sm text-gray-600 mt-1">{supplier.description}</p>
                <div className="mt-2 text-xs text-gray-500">
                  Formats: {supplier.supported_formats.join(', ')}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* File Upload */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Upload Documents</h3>
        
        <div
          className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-primary-400 transition-colors"
          onDrop={handleDrop}
          onDragOver={handleDragOver}
        >
          <Upload className="mx-auto h-12 w-12 text-gray-400" />
          <div className="mt-4">
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="btn btn-primary"
            >
              Select Files
            </button>
            <p className="mt-2 text-sm text-gray-600">
              or drag and drop PDF files here
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept=".pdf,.xlsx,.xls"
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>

        {selectedFiles.length > 0 && (
          <div className="mt-4">
            <h4 className="font-medium text-gray-900 mb-2">Selected Files:</h4>
            <div className="space-y-2">
              {selectedFiles.map((file, index) => (
                <div key={index} className="flex items-center space-x-2 text-sm">
                  <FileText className="h-4 w-4 text-gray-400" />
                  <span>{file.name}</span>
                  <span className="text-gray-500">({(file.size / 1024 / 1024).toFixed(2)} MB)</span>
                </div>
              ))}
            </div>
            <button
              onClick={processDocuments}
              disabled={isProcessing}
              className="btn btn-primary mt-4 flex items-center"
            >
              {isProcessing ? (
                <>
                  <Loader className="h-4 w-4 mr-2 animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <Upload className="h-4 w-4 mr-2" />
                  Process Documents
                </>
              )}
            </button>
          </div>
        )}
      </div>

      {/* Processing Jobs */}
      {jobs.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Processing Jobs</h3>
          <div className="space-y-4">
            {jobs.map((job) => (
              <div key={job.id} className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    {getStatusIcon(job.status)}
                    <div>
                      <h4 className="font-medium text-gray-900">{job.input_file}</h4>
                      <p className="text-sm text-gray-500">
                        Supplier: {job.supplier} • Created: {new Date(job.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(job.status)}`}>
                      {job.status}
                    </span>
                    {job.status === 'completed' && job.output_file && (
                      <button className="btn btn-secondary flex items-center text-sm">
                        <Download className="h-4 w-4 mr-1" />
                        Download
                      </button>
                    )}
                  </div>
                </div>
                {job.error_message && (
                  <p className="mt-2 text-sm text-red-600">{job.error_message}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
} 