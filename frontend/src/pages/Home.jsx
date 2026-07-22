import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Upload from '../components/Upload'
import { uploadFile } from '../services/api'

function Home() {
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!file) {
      setStatus('Please choose a file first.')
      return
    }

    setLoading(true)
    setStatus('Uploading dataset...')
    try {
      const data = await uploadFile(file)
      setStatus('Upload successful! Redirecting to results...')
      navigate('/result', { state: { filename: data.filename } })
    } catch (error) {
      setStatus(error.response?.data?.error || 'Upload failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="container">
      <section className="hero card">
        <div className="hero-copy">
          <span className="eyebrow">AI Data Leakage Detection</span>
          <h2>Protect model integrity with smarter dataset analysis.</h2>
          <p>Upload a dataset to identify leakage risk, duplicate records, and feature contamination with an easy-to-use interface.</p>
          <div className="hero-actions">
            <button className="btn btn-primary" onClick={handleSubmit} disabled={!file || loading}>
              {loading ? 'Analyzing...' : 'Upload and Analyze'}
            </button>
            <button className="btn btn-secondary" onClick={() => setFile(null)}>
              Reset file
            </button>
          </div>
          {status && <p className="status">{status}</p>}
        </div>

        <div className="hero-panel card panel">
          <div className="panel-header">
            <h3>Upload dataset</h3>
            <span className="badge">All supported formats</span>
          </div>
          <p>Select a file to scan for duplicates, leakage, and contamination.</p>
          <p className="upload-hint">Supported file formats: CSV, TSV, Excel, JSON, TXT, Parquet.</p>
          <Upload file={file} setFile={setFile} />
        </div>
      </section>

      <section className="card feature-grid grid-large">
        <div className="feature-card feature-highlight">
          <h4>Auto data validation</h4>
          <p>Automatically surfacing risk factors and dataset issues before training begins.</p>
        </div>
        <div className="feature-card">
          <h4>Feature contamination</h4>
          <p>Detect features that are strongly correlated with the target and may leak information.</p>
        </div>
        <div className="feature-card">
          <h4>Duplicate detection</h4>
          <p>Highlight duplicate records that can introduce bias or invalidate evaluation results.</p>
        </div>
        <div className="feature-card">
          <h4>Clean reporting</h4>
          <p>Export analysis results as PDF for auditing and collaboration.</p>
        </div>
      </section>

      <section className="card workflow-section">
        <h3>How it works</h3>
        <div className="workflow-steps">
          <div className="workflow-step">
            <span>1</span>
            <div>
              <h4>Upload dataset</h4>
              <p>Select any supported file type: CSV, TSV, Excel, JSON, TXT, or Parquet.</p>
            </div>
          </div>
          <div className="workflow-step">
            <span>2</span>
            <div>
              <h4>Analyze risks</h4>
              <p>Inspect leakage score, duplicate rows, and contamination signals.</p>
            </div>
          </div>
          <div className="workflow-step">
            <span>3</span>
            <div>
              <h4>Export report</h4>
              <p>Download a results report for review or sharing with stakeholders.</p>
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}

export default Home
