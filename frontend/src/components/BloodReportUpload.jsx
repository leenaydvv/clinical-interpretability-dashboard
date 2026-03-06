import React, { useState } from 'react'
import axios from 'axios'

function BloodReportUpload({ onLabParameters }) {
  const [file, setFile] = useState(null)
  const [manualMode, setManualMode] = useState(false)
  const [manualData, setManualData] = useState({
    WBC: { value: '', unit: '×10³/μL' },
    CRP: { value: '', unit: 'mg/L' },
    ESR: { value: '', unit: 'mm/hr' },
    Hemoglobin: { value: '', unit: 'g/dL' },
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
    setError(null)
  }

  const handleManualValueChange = (param, field, value) => {
    setManualData((prev) => ({
      ...prev,
      [param]: {
        ...prev[param],
        [field]: value,
      },
    }))
  }

  const handleFileUpload = async () => {
    if (!file) {
      setError('Please select a CSV file')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await axios.post('/api/parse-blood-report', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      onLabParameters(response.data.parameters)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to parse blood report')
      console.error('Upload error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleManualSubmit = async () => {
    setLoading(true)
    setError(null)

    try {
      // Filter out empty values
      const data = {}
      Object.keys(manualData).forEach((key) => {
        if (manualData[key].value) {
          data[key] = {
            value: parseFloat(manualData[key].value),
            unit: manualData[key].unit,
          }
        }
      })

      const response = await axios.post('/api/parse-blood-report', null, {
        params: {
          manual_data: JSON.stringify(data),
        },
        headers: {
          'Content-Type': 'application/json',
        },
      })

      onLabParameters(response.data.parameters)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to parse manual entry')
      console.error('Submit error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex space-x-4">
        <button
          onClick={() => setManualMode(false)}
          className={`flex-1 py-2 px-4 rounded-md font-medium ${
            !manualMode
              ? 'bg-blue-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Upload CSV
        </button>
        <button
          onClick={() => setManualMode(true)}
          className={`flex-1 py-2 px-4 rounded-md font-medium ${
            manualMode
              ? 'bg-blue-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Manual Entry
        </button>
      </div>

      {!manualMode ? (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Upload Blood Report (CSV)
            </label>
            <input
              type="file"
              accept=".csv"
              onChange={handleFileChange}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
          </div>
          <button
            onClick={handleFileUpload}
            disabled={!file || loading}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
          >
            {loading ? 'Parsing...' : 'Parse Report'}
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="space-y-3">
            {Object.keys(manualData).map((param) => (
              <div key={param} className="flex items-center space-x-2">
                <label className="w-32 text-sm font-medium text-gray-700">
                  {param}:
                </label>
                <input
                  type="number"
                  step="0.1"
                  value={manualData[param].value}
                  onChange={(e) =>
                    handleManualValueChange(param, 'value', e.target.value)
                  }
                  placeholder="Value"
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
                <span className="text-sm text-gray-600 w-20">
                  {manualData[param].unit}
                </span>
              </div>
            ))}
          </div>
          <button
            onClick={handleManualSubmit}
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
          >
            {loading ? 'Processing...' : 'Submit Lab Values'}
          </button>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}
    </div>
  )
}

export default BloodReportUpload

