import React, { useState } from 'react'

function ExplainabilityVisualizations({ visualizations }) {
  const [selectedMethod, setSelectedMethod] = useState('gradcam')

  const methods = [
    { key: 'gradcam', label: 'Grad-CAM', description: 'Gradient-weighted Class Activation Mapping' },
    { key: 'gradcam_plus', label: 'Grad-CAM++', description: 'Improved localization with higher resolution' },
    { key: 'saliency', label: 'Saliency Map', description: 'Vanilla gradient-based saliency' },
    { key: 'occlusion', label: 'Occlusion Sensitivity', description: 'Sensitivity to local occlusions' },
    { key: 'integrated_gradients', label: 'Integrated Gradients', description: 'Axiomatic attribution method' },
  ]

  if (!visualizations) {
    return null
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">
        Explainability Visualizations
      </h2>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Visualization Method
        </label>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
          {methods.map((method) => (
            <button
              key={method.key}
              onClick={() => setSelectedMethod(method.key)}
              className={`p-3 text-left rounded-md border transition-colors ${
                selectedMethod === method.key
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="font-medium text-sm text-gray-900">{method.label}</div>
              <div className="text-xs text-gray-600 mt-1">{method.description}</div>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-4">
        <div className="bg-gray-100 rounded-lg p-4 flex items-center justify-center min-h-[300px]">
          {visualizations[selectedMethod] ? (
            <img
              src={visualizations[selectedMethod]}
              alt={`${methods.find(m => m.key === selectedMethod)?.label} visualization`}
              className="max-w-full h-auto rounded border border-gray-300"
            />
          ) : (
            <div className="text-gray-500">Visualization not available</div>
          )}
        </div>
      </div>

      <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded text-sm text-blue-800">
        <strong>Interpretation:</strong> These visualizations highlight regions of the image that 
        contributed most to the AI's prediction. Red/yellow areas indicate higher importance.
      </div>
    </div>
  )
}

export default ExplainabilityVisualizations



