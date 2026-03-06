import React from 'react'

function PredictionDisplay({ prediction }) {
  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600'
    if (confidence >= 0.6) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getConfidenceBgColor = (confidence) => {
    if (confidence >= 0.8) return 'bg-green-100'
    if (confidence >= 0.6) return 'bg-yellow-100'
    return 'bg-red-100'
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">
        AI Prediction
      </h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Predicted Condition
          </label>
          <div className="text-2xl font-bold text-gray-900">
            {prediction.prediction}
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Confidence Score
          </label>
          <div className="flex items-center space-x-3">
            <div className="flex-1 bg-gray-200 rounded-full h-4">
              <div
                className={`h-4 rounded-full ${getConfidenceBgColor(prediction.confidence)}`}
                style={{ width: `${prediction.confidence * 100}%` }}
              />
            </div>
            <span className={`text-lg font-semibold ${getConfidenceColor(prediction.confidence)}`}>
              {(prediction.confidence * 100).toFixed(1)}%
            </span>
          </div>
        </div>

        {prediction.probabilities && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Class Probabilities
            </label>
            <div className="space-y-2">
              {['Normal', 'Pneumonia', 'Other'].map((className, idx) => (
                <div key={idx} className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">{className}</span>
                  <span className="text-sm font-medium text-gray-900">
                    {(prediction.probabilities[idx] * 100).toFixed(1)}%
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {prediction.disclaimer && (
          <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded text-sm text-yellow-800">
            {prediction.disclaimer}
          </div>
        )}
      </div>
    </div>
  )
}

export default PredictionDisplay



