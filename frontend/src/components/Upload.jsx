import React from 'react'

function Upload({ file, setFile }) {
  return (
    <label className="file-upload">
      <div className="upload-dropzone">
        <p>{file ? file.name : 'Drag & drop a file, or click to browse'}</p>
        <span className="upload-note">Support all file types: CSV, XLSX, JSON, TSV, TXT, and more</span>
      </div>
      <input
        type="file"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />
    </label>
  )
}

export default Upload
