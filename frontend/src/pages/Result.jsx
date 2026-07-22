import React, { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { getPrediction, getDatasetColumns, downloadReport, downloadCleaned, saveCleaned, downloadSavedCleaned, listSavedCleaned, getCleaningReport } from '../services/api'
import Dashboard from '../components/Dashboard'
import RiskMeter from '../components/RiskMeter'
import CorrelationHeatmap from '../components/CorrelationHeatmap'
import ImportanceChart from '../components/ImportanceChart'
import LeakageTable from '../components/LeakageTable'
import Footer from '../components/Footer'

function Result() {
  const location = useLocation()
  const navigate = useNavigate()
  const filename = location.state?.filename
  const [analysis, setAnalysis] = useState(null)
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(false)
  const [savedInfo, setSavedInfo] = useState(null)
  const [savedList, setSavedList] = useState([])
  const [fetchedReport, setFetchedReport] = useState(null)
  const [columns, setColumns] = useState([])
  const [targetColumn, setTargetColumn] = useState('')

  const inferTargetColumn = (availableColumns) => {
    const preferredNames = ['target', 'label', 'outcome', 'class', 'y', 'profit']
    return availableColumns.find((column) => preferredNames.includes(column.toLowerCase())) || ''
  }

  const handleFetchReport = async () => {
    if (!filename) return
    setLoading(true)
    try {
      const resp = await getCleaningReport(filename, targetColumn)
      setFetchedReport(resp.cleaning_report)
      setStatus('Cleaning report fetched.')
    } catch (err) {
      setStatus('Failed to fetch cleaning report.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (!filename) setStatus('No file selected. Please go back and upload a dataset.')
    fetchSavedList()
  }, [filename])

  useEffect(() => {
    async function fetchColumns() {
      if (!filename) return
      try {
        const availableColumns = await getDatasetColumns(filename)
        setColumns(availableColumns)
        setTargetColumn(inferTargetColumn(availableColumns))
      } catch (error) {
        setStatus(error.response?.data?.error || 'Unable to read dataset columns.')
      }
    }
    fetchColumns()
  }, [filename])

  useEffect(() => {
    if (!filename || !columns.length) return
    async function fetchAnalysis() {
      setLoading(true)
      try {
        const result = await getPrediction(filename, targetColumn)
        setAnalysis(result)
      } catch (error) {
        setStatus(error.response?.data?.error || 'Analysis failed.')
      } finally {
        setLoading(false)
      }
    }
    fetchAnalysis()
  }, [filename, columns, targetColumn])

  const fetchSavedList = async () => {
    try {
      const files = await listSavedCleaned()
      setSavedList(files)
    } catch (err) {
      // ignore errors silently
    }
  }

  const handleDownload = async () => {
    if (!filename) return

    try {
      const blob = await downloadReport(filename, targetColumn)
      const url = window.URL.createObjectURL(new Blob([blob]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', 'leakage_report.pdf')
      document.body.appendChild(link)
      link.click()
      link.parentNode.removeChild(link)
      setStatus('Report download started.')
    } catch (error) {
      setStatus(error.response?.data?.error || 'Failed to download report.')
    }
  }

  const handleDownloadCleaned = async () => {
    if (!filename) return

    try {
      const blob = await downloadCleaned(filename, targetColumn)
      const url = window.URL.createObjectURL(new Blob([blob]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', 'cleaned_dataset.csv')
      document.body.appendChild(link)
      link.click()
      link.parentNode.removeChild(link)
      setStatus('Cleaned dataset download started.')
    } catch (error) {
      setStatus(error.response?.data?.error || 'Failed to download cleaned dataset.')
    }
  }

  const handleSaveCleaned = async () => {
    if (!filename) return
    setLoading(true)
    try {
      const resp = await saveCleaned(filename, targetColumn)
      setSavedInfo(resp)
      setStatus(`Cleaned dataset saved as ${resp.filename}`)
    } catch (error) {
      setStatus(error.response?.data?.error || 'Failed to save cleaned dataset.')
    } finally {
      setLoading(false)
    }
  }

  const handleDownloadSaved = async () => {
    if (!savedInfo?.filename) return
    setLoading(true)
    try {
      const blob = await downloadSavedCleaned(savedInfo.filename)
      const url = window.URL.createObjectURL(new Blob([blob]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', savedInfo.filename)
      document.body.appendChild(link)
      link.click()
      link.parentNode.removeChild(link)
      setStatus('Saved cleaned dataset download started.')
    } catch (error) {
      setStatus(error.response?.data?.error || 'Failed to download saved cleaned dataset.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="container">
      <div className="page-header">
        <div>
          <h2>Analysis Result</h2>
          <p>Review the leakage score and dataset diagnostics from your upload.</p>
        </div>
        <div className="page-actions">
          <button className="btn btn-secondary" onClick={() => navigate('/')}>
            Upload another file
          </button>
          <button className="btn btn-outline" onClick={handleDownloadCleaned} disabled={!analysis || loading}>
            Download cleaned data
          </button>
          <button className="btn" onClick={handleSaveCleaned} disabled={!analysis || loading}>
            {loading ? 'Saving...' : 'Save cleaned dataset'}
          </button>
          {savedInfo?.filename && (
            <button className="btn btn-secondary" onClick={handleDownloadSaved}>
              Download saved cleaned file
            </button>
          )}
          <button className="btn btn-outline" onClick={handleFetchReport} disabled={!analysis || loading}>
            Fetch cleaning report
          </button>
          <button className="btn btn-outline" onClick={fetchSavedList}>
            Refresh saved list
          </button>
          <button className="btn btn-primary" onClick={handleDownload} disabled={!analysis || loading}>
            {loading ? 'Loading...' : 'Download PDF Report'}
          </button>
        </div>
      </div>

      {filename && (
        <section className="card target-selector">
          <div>
            <h3>Target column</h3>
            <p>Select the value your model predicts. Leakage checks use this column to evaluate suspicious feature relationships.</p>
          </div>
          <select value={targetColumn} onChange={(event) => setTargetColumn(event.target.value)} disabled={loading || columns.length === 0}>
            <option value="">No target selected — duplicate checks only</option>
            {columns.map((column) => <option key={column} value={column}>{column}</option>)}
          </select>
        </section>
      )}

      {!filename && <p className="status">{status}</p>}
      {analysis && (
        <>
          <section className="summary-cards">
            <div className="summary-card">
              <span>Leakage score</span>
              <strong>{analysis.leakage_score.toFixed(2)}</strong>
            </div>
            <div className="summary-card">
              <span>Duplicate rows</span>
              <strong>{analysis.duplicate_rows}</strong>
            </div>
            <div className="summary-card">
              <span>Columns analyzed</span>
              <strong>{analysis.num_columns}</strong>
            </div>
            {analysis.cleaning_report && (
              <>
                <div className="summary-card">
                  <span>Missing values</span>
                  <strong>{analysis.cleaning_report.total_missing_values}</strong>
                </div>
                <div className="summary-card">
                  <span>Features removed</span>
                  <strong>{analysis.cleaning_report.features_removed_count}</strong>
                </div>
                <div className="summary-card">
                  <span>Duplicates removed</span>
                  <strong>{analysis.cleaning_report.duplicates_removed}</strong>
                </div>
              </>
            )}
          </section>

          <section className="metrics-grid">
            <Dashboard analysis={analysis} />
            <RiskMeter score={analysis.leakage_score} />
          </section>

          <section className="analysis-grid">
            <ImportanceChart score={analysis.leakage_score} />
            <CorrelationHeatmap info={analysis.leakage_reasons} />
          </section>

          <LeakageTable duplicates={analysis.duplicate_samples} />

          {analysis.cleaning_report && (
            <section className="card">
              <h4>Cleaning Report</h4>
              <p>Total missing values: <strong>{analysis.cleaning_report.total_missing_values}</strong></p>
              <p>Duplicates removed: <strong>{analysis.cleaning_report.duplicates_removed}</strong></p>
              <p>Features removed ({analysis.cleaning_report.features_removed_count}):</p>
              {analysis.cleaning_report.features_removed && analysis.cleaning_report.features_removed.length > 0 ? (
                <ul>
                  {analysis.cleaning_report.features_removed.map((f) => (
                    <li key={f}>{f}</li>
                  ))}
                </ul>
              ) : (
                <p>No features removed.</p>
              )}
            </section>
          )}

            {fetchedReport && (
              <section className="card">
                <h4>Fetched Cleaning Report (raw)</h4>
                <pre style={{ whiteSpace: 'pre-wrap' }}>{JSON.stringify(fetchedReport, null, 2)}</pre>
              </section>
            )}

          <section className="card">
            <h4>Saved cleaned datasets</h4>
            {savedList.length === 0 && <p className="status">No saved cleaned datasets found.</p>}
            {savedList.length > 0 && (
              <ul>
                {savedList.map((f) => (
                  <li key={f} style={{ marginBottom: 8 }}>
                    {f}{' '}
                    <button className="btn btn-secondary" onClick={async () => {
                      try {
                        const blob = await downloadSavedCleaned(f)
                        const url = window.URL.createObjectURL(new Blob([blob]))
                        const link = document.createElement('a')
                        link.href = url
                        link.setAttribute('download', f)
                        document.body.appendChild(link)
                        link.click()
                        link.parentNode.removeChild(link)
                      } catch (err) {
                        setStatus('Failed to download saved file.')
                      }
                    }}>Download</button>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <Footer />
        </>
      )}
      {status && <p className="status">{status}</p>}
    </main>
  )
}

export default Result
