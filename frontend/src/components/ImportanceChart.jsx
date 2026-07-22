import React from 'react'

function ImportanceChart({ score }) {
  if (score == null) return null
  return (
    <div className="card">
      <h2>Importance Chart</h2>
      <p>Estimated leakage importance score: {score.toFixed(2)}</p>
    </div>
  )
}

export default ImportanceChart
