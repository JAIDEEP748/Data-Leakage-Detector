import React from 'react'

function RiskMeter({ score }) {
  if (score == null) return null
  const color = score > 0.7 ? '#dc2626' : score > 0.4 ? '#f59e0b' : '#16a34a'

  return (
    <div className="card">
      <h2>Risk Meter</h2>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{ flex: 1, background: '#e5e7eb', borderRadius: 12, height: 20 }}>
          <div style={{ width: `${score * 100}%`, background: color, height: '100%', borderRadius: 12 }} />
        </div>
        <span>{(score * 100).toFixed(0)}%</span>
      </div>
    </div>
  )
}

export default RiskMeter
