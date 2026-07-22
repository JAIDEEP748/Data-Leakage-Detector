import React from 'react'

function LeakageTable({ duplicates }) {
  if (!duplicates || duplicates.length === 0) return null

  return (
    <div className="card">
      <h2>Duplicate Samples</h2>
      <table style={{ width: '100%', borderCollapse: 'collapse' }}>
        <thead>
          <tr>
            {Object.keys(duplicates[0]).map((col) => (
              <th key={col} style={{ borderBottom: '1px solid #ddd', textAlign: 'left', padding: 8 }}>
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {duplicates.map((row, idx) => (
            <tr key={idx}>
              {Object.values(row).map((value, valueIdx) => (
                <td key={valueIdx} style={{ padding: 8, borderBottom: '1px solid #f3f4f6' }}>
                  {String(value)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default LeakageTable
