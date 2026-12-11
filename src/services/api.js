import axios from 'axios'

const API = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? 'http://localhost:5000/api' : ''),
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

export const calculateTrip = (data) => API.post('/plan', data)
export const getBikes = () => API.get('/bikes')
export const validateTrips = (data = {}) => API.post('/validate', data)

export function getErrorMessage(error) {
  if (axios.isAxiosError(error)) {
    if (error.response?.data) {
      const responseMessage = error.response.data.message || error.response.data.error
      if (responseMessage) return responseMessage
    }
    if (error.code === 'ECONNABORTED') return 'The request timed out. Please try again.'
    if (!error.response) return 'Cannot connect to the backend. Check the API URL and try again.'
    return `The backend returned a ${error.response.status} response.`
  }
  return error instanceof Error ? error.message : 'An unexpected error occurred.'
}

export function getApiStatus(error) {
  return axios.isAxiosError(error) && error.response ? 'online' : 'offline'
}

export default API