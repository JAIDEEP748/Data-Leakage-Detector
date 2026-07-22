import React from 'react'

function Dashboard({ analysis }) {
  if (!analysis) return null

  return (
    <div className="card">
      <h2>Leakage Summary</h2>
      <p>Rows: {analysis.num_rows}</p>
      <p>Columns: {analysis.num_columns}</p>
      <p>Duplicate rows: {analysis.duplicate_rows}</p>
      <p>Leakage score: {analysis.leakage_score.toFixed(2)}</p>
    </div>
  )
}

export default Dashboard
