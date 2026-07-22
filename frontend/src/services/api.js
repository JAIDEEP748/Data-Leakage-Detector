import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001/api'

export async function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await axios.post(`${API_BASE}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  return response.data
}

export async function getDatasetColumns(filename) {
  const response = await axios.post(`${API_BASE}/columns`, { filename })
  return response.data.columns || []
}

export async function getPrediction(filename, targetColumn) {
  const response = await axios.post(`${API_BASE}/predict`, { filename, target_column: targetColumn || null })
  return response.data
}

export async function downloadReport(filename, targetColumn) {
  const response = await axios.post(
    `${API_BASE}/report`,
    { filename, target_column: targetColumn || null },
    { responseType: 'blob' }
  )
  return response.data
}

export async function downloadCleaned(filename, targetColumn) {
  const response = await axios.post(
    `${API_BASE}/cleaned`,
    { filename, target_column: targetColumn || null },
    { responseType: 'blob' }
  )
  return response.data
}

export async function saveCleaned(filename, targetColumn) {
  const response = await axios.post(`${API_BASE}/cleaned/save`, { filename, target_column: targetColumn || null })
  return response.data
}

export async function downloadSavedCleaned(savedFilename) {
  const response = await axios.get(`${API_BASE}/cleaned/download/${encodeURIComponent(savedFilename)}`, {
    responseType: 'blob'
  })
  return response.data
}

export async function listSavedCleaned() {
  const response = await axios.get(`${API_BASE}/cleaned/list`)
  return response.data.files || []
}

export async function getSavedCleanedMetadata() {
  const response = await axios.get(`${API_BASE}/cleaned/metadata`)
  return response.data.metadata || {}
}

export async function deleteSavedCleaned(filename) {
  const response = await axios.post(`${API_BASE}/cleaned/delete`, { filename })
  return response.data
}

export async function renameSavedCleaned(oldFilename, newFilename) {
  const response = await axios.post(`${API_BASE}/cleaned/rename`, { old_filename: oldFilename, new_filename: newFilename })
  return response.data
}

export async function setExpirySavedCleaned(filename, days) {
  const response = await axios.post(`${API_BASE}/cleaned/expire`, { filename, days })
  return response.data
}

export async function getCleaningReport(filename, targetColumn) {
  const response = await axios.post(`${API_BASE}/cleaned/report`, { filename, target_column: targetColumn || null })
  return response.data
}
