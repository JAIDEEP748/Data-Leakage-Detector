import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Upload from '../components/Upload'
import { uploadFile } from '../services/api'

function Home() {
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!file) {
      setStatus('Please choose a file first.')
      return
    }

    try {
      const data = await uploadFile(file)
      setStatus('Upload successful! Redirecting to results...')
      navigate('/result', { state: { filename: data.filename } })
    } catch (error) {
      setStatus(error.response?.data?.error || 'Upload failed.')
    }
  }

  return (
    <main className="container">
      <div className="card">
        <h1>Upload your dataset</h1>
        <p>Upload a CSV or Excel file to detect data leakage risks.</p>
        <form onSubmit={handleSubmit}>
          <Upload file={file} setFile={setFile} />
          <button type="submit">Upload and Analyze</button>
        </form>
        {status && <p className="status">{status}</p>}
      </div>
    </main>
  )
}

export default Home
