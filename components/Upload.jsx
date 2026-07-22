import React from 'react'

function Upload({ file, setFile }) {
  return (
    <div className="card">
      <h2>Upload Dataset</h2>
      <input
        type="file"
        accept=".csv, .xlsx"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />
      {file && <p>Selected file: {file.name}</p>}
    </div>
  )
}

export default Upload
