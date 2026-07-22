import React, { useEffect, useState } from 'react'
import {
  listSavedCleaned,
  downloadSavedCleaned,
  deleteSavedCleaned,
  renameSavedCleaned,
  setExpirySavedCleaned,
  getSavedCleanedMetadata
} from '../services/api'

function SavedFiles() {
  const [files, setFiles] = useState([])
  const [meta, setMeta] = useState({})
  const [renames, setRenames] = useState({})
  const [expiryDays, setExpiryDays] = useState({})

  const refresh = async () => {
    const f = await listSavedCleaned()
    setFiles(f)
    const m = await getSavedCleanedMetadata()
    setMeta(m)
  }

  useEffect(() => {
    refresh()
  }, [])

  const handleDownload = async (name) => {
    const blob = await downloadSavedCleaned(name)
    const url = window.URL.createObjectURL(new Blob([blob]))
    const a = document.createElement('a')
    a.href = url
    a.download = name
    document.body.appendChild(a)
    a.click()
    a.remove()
    window.URL.revokeObjectURL(url)
  }

  const handleDelete = async (name) => {
    if (!window.confirm(`Delete ${name}?`)) return
    await deleteSavedCleaned(name)
    refresh()
  }

  const handleRename = async (oldName) => {
    const newName = renames[oldName]
    if (!newName) return
    await renameSavedCleaned(oldName, newName)
    refresh()
  }

  const handleSetExpiry = async (name) => {
    const days = expiryDays[name]
    if (!days) return
    await setExpirySavedCleaned(name, days)
    refresh()
  }

  return (
    <div className="container saved-files-page">
      <h2>Saved Cleaned Files</h2>
      <button onClick={refresh} className="btn">Refresh saved list</button>

      <table className="saved-files-table">
        <thead>
          <tr>
            <th>Filename</th>
            <th>Size</th>
            <th>Saved at</th>
            <th>Expiry</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {files.map((f) => {
            const info = meta[f] || {}
            const savedAt = info.saved_at ? new Date(info.saved_at * 1000).toLocaleString() : '-'
            const expiry = info.expiry ? new Date(info.expiry * 1000).toLocaleString() : '-'
            return (
              <tr key={f}>
                <td>{f}</td>
                <td>{info.size ? `${(info.size/1024).toFixed(1)} KB` : '-'}</td>
                <td>{savedAt}</td>
                <td>{expiry}</td>
                <td>
                  <button className="btn" onClick={() => handleDownload(f)}>Download</button>
                  <button className="btn danger" onClick={() => handleDelete(f)}>Delete</button>
                  <div className="inline-actions">
                    <input
                      placeholder="new name.csv"
                      value={renames[f] || ''}
                      onChange={(e) => setRenames({...renames, [f]: e.target.value})}
                    />
                    <button className="btn" onClick={() => handleRename(f)}>Rename</button>
                  </div>
                  <div className="inline-actions">
                    <input
                      placeholder="days"
                      type="number"
                      value={expiryDays[f] || ''}
                      onChange={(e) => setExpiryDays({...expiryDays, [f]: e.target.value})}
                      style={{width: '80px'}}
                    />
                    <button className="btn" onClick={() => handleSetExpiry(f)}>Set expiry</button>
                  </div>
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>

      {files.length === 0 && <p>No saved cleaned files yet.</p>}
    </div>
  )
}

export default SavedFiles
