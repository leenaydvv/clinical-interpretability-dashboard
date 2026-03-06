import React, { useState } from 'react'
import ImageUpload from './components/ImageUpload'
import PredictionDisplay from './components/PredictionDisplay'
import ExplainabilityVisualizations from './components/ExplainabilityVisualizations'
import BloodReportUpload from './components/BloodReportUpload'
import LabParameterTable from './components/LabParameterTable'
import ImageLabCorrelation from './components/ImageLabCorrelation'
import SafetyDisclaimer from './components/SafetyDisclaimer'

function App() {
  const [prediction, setPrediction] = useState(null)
  const [labParameters, setLabParameters] = useState([])
  const [correlation, setCorrelation] = useState(null)
  const [imageType, setImageType] = useState('xray')

  const handlePrediction = (predData) => {
    setPrediction(predData)
    // Reset correlation when new prediction is made
    if (labParameters.length > 0) {
      correlateData(predData, labParameters)
    }
  }

  const handleLabParameters = (params) => {
    setLabParameters(params)
    if (prediction) {
      correlateData(prediction, params)
    }
  }

  const correlateData = async (pred, labs) => {
    try {
      const response = await fetch('/api/correlate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          predicted_disease: pred.prediction,
          confidence: pred.confidence,
          lab_parameters: labs,
        }),
      })
      const data = await response.json()
      setCorrelation(data)
    } catch (error) {
      console.error('Correlation error:', error)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <h1 className="text-2xl font-bold text-gray-900">
            Clinical Interpretability Dashboard
          </h1>
          <p className="text-sm text-gray-600 mt-1">
            Explainable AI Decision Support for Medical Imaging Diagnosis
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <SafetyDisclaimer />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Left Column: Image Upload and Prediction */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                Medical Image Upload
              </h2>
              <ImageUpload
                onPrediction={handlePrediction}
                imageType={imageType}
                onImageTypeChange={setImageType}
              />
            </div>

            {prediction && (
              <>
                <PredictionDisplay prediction={prediction} />
                <ExplainabilityVisualizations visualizations={prediction.visualizations} />
              </>
            )}
          </div>

          {/* Right Column: Blood Report and Correlation */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                Blood Report Upload
              </h2>
              <BloodReportUpload onLabParameters={handleLabParameters} />
            </div>

            {labParameters.length > 0 && (
              <LabParameterTable parameters={labParameters} />
            )}

            {correlation && (
              <ImageLabCorrelation correlation={correlation} />
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

export default App



