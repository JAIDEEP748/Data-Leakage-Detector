import axios from 'axios'

const API_BASE = 'http://localhost:5001/api'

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

export async function getPrediction(filename) {
  const response = await axios.post(`${API_BASE}/predict`, { filename })
  return response.data
}

export async function downloadReport(filename) {
  const response = await axios.post(
    `${API_BASE}/report`,
    { filename },
    { responseType: 'blob' }
  )
  return response.data
}
