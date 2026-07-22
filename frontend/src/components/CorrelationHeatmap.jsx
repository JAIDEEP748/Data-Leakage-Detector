import React from 'react'

function CorrelationHeatmap({ info }) {
  if (!info) return null
  return (
    <div className="card">
      <h2>Leakage Insights</h2>
      <p>{info.length > 0 ? info.join(', ') : 'No strong leakage signals identified.'}</p>
    </div>
  )
}

export default CorrelationHeatmap
