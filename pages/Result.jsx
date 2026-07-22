import React, { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { getPrediction, downloadReport } from '../services/api'
import Dashboard from '../components/Dashboard'
import RiskMeter from '../components/RiskMeter'
import CorrelationHeatmap from '../components/CorrelationHeatmap'
import ImportanceChart from '../components/ImportanceChart'
import LeakageTable from '../components/LeakageTable'
import Footer from '../components/Footer'

function Result() {
  const location = useLocation()
  const filename = location.state?.filename
  const [analysis, setAnalysis] = useState(null)
  const [status, setStatus] = useState('')

  useEffect(() => {
    async function fetchAnalysis() {
      if (!filename) {
        setStatus('No file selected. Please go back and upload a dataset.')
        return
      }

      try {
        const result = await getPrediction(filename)
        setAnalysis(result)
      } catch (error) {
        setStatus(error.response?.data?.error || 'Analysis failed.')
      }
    }
    fetchAnalysis()
  }, [filename])

  const handleDownload = async () => {
    if (!filename) return

    try {
      const blob = await downloadReport(filename)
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

  return (
    <main className="container">
      {!filename && <p>{status}</p>}
      {analysis && (
        <>
          <Dashboard analysis={analysis} />
          <RiskMeter score={analysis.leakage_score} />
          <ImportanceChart score={analysis.leakage_score} />
          <CorrelationHeatmap info={analysis.leakage_reasons} />
          <LeakageTable duplicates={analysis.duplicate_samples} />
          <div className="card">
            <button onClick={handleDownload}>Download PDF Report</button>
          </div>
          <Footer />
        </>
      )}
      {status && <p className="status">{status}</p>}
    </main>
  )
}

export default Result
