import React from 'react'

function ImageLabCorrelation({ correlation }) {
  if (!correlation) {
    return null
  }

  const getAgreementColor = (agreement) => {
    switch (agreement) {
      case 'strong_agreement':
        return 'bg-green-100 text-green-800 border-green-300'
      case 'partial_support':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'inconsistent':
        return 'bg-red-100 text-red-800 border-red-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  const getAgreementLabel = (agreement) => {
    switch (agreement) {
      case 'strong_agreement':
        return '✓ Strong Agreement'
      case 'partial_support':
        return '⚠ Partial Support'
      case 'inconsistent':
        return '✗ Inconsistent'
      default:
        return 'Unknown'
    }
  }

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'bg-green-500'
    if (confidence >= 0.6) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">
        Image–Lab Correlation
      </h2>

      <div className="space-y-4">
        {/* Agreement Status */}
        <div
          className={`p-4 rounded-lg border-2 ${getAgreementColor(correlation.agreement)}`}
        >
          <div className="flex items-center justify-between">
            <span className="font-semibold text-lg">
              {getAgreementLabel(correlation.agreement)}
            </span>
            <span className="text-sm">
              Agreement Score: {(correlation.agreement_score * 100).toFixed(0)}%
            </span>
          </div>
        </div>

        {/* Combined Confidence */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Combined Decision Support Confidence
          </label>
          <div className="space-y-2">
            <div className="flex items-center space-x-3">
              <div className="flex-1 bg-gray-200 rounded-full h-6">
                <div
                  className={`h-6 rounded-full ${getConfidenceColor(
                    correlation.combined_confidence
                  )} flex items-center justify-end pr-2`}
                  style={{ width: `${correlation.combined_confidence * 100}%` }}
                >
                  <span className="text-xs font-semibold text-white">
                    {(correlation.combined_confidence * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>
            <div className="text-sm text-gray-600">
              Level: <span className="font-semibold">{correlation.confidence_level}</span>
            </div>
          </div>
        </div>

        {/* Matches */}
        {correlation.matches && correlation.matches.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Supporting Markers ({correlation.matches.length})
            </h3>
            <div className="space-y-1">
              {correlation.matches.map((match, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between p-2 bg-green-50 rounded text-sm"
                >
                  <span className="font-medium text-gray-900">{match.marker}</span>
                  <span className="text-gray-600">
                    {match.value} ({match.status})
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Mismatches */}
        {correlation.mismatches && correlation.mismatches.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Conflicting Markers ({correlation.mismatches.length})
            </h3>
            <div className="space-y-1">
              {correlation.mismatches.map((mismatch, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between p-2 bg-yellow-50 rounded text-sm"
                >
                  <span className="font-medium text-gray-900">{mismatch.marker}</span>
                  <span className="text-gray-600">
                    {mismatch.value} ({mismatch.status}, expected: {mismatch.expected})
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Missing */}
        {correlation.missing && correlation.missing.length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Missing Markers ({correlation.missing.length})
            </h3>
            <div className="flex flex-wrap gap-2">
              {correlation.missing.map((marker, idx) => (
                <span
                  key={idx}
                  className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm"
                >
                  {marker}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Interpretation */}
        {correlation.interpretation && (
          <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded text-sm text-blue-800">
            <strong>Clinical Interpretation:</strong> {correlation.interpretation}
          </div>
        )}

        {/* Disclaimer */}
        {correlation.disclaimer && (
          <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded text-sm text-yellow-800">
            {correlation.disclaimer}
          </div>
        )}
      </div>
    </div>
  )
}

export default ImageLabCorrelation



