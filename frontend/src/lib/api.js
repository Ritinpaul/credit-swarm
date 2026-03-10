/**
 * API client — wraps axios with base URL and error handling.
 * All API calls from pages/components import from here.
 */
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 60_000,
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || 'Request failed'
    console.error('[API Error]', msg)
    return Promise.reject(new Error(msg))
  }
)

// ── Endpoints ────────────────────────────────────────────────────────────────

/** Upload company documents. Returns { analysis_id, company_name, ... } */
export async function uploadDocuments(companyName, files, sector = '') {
  const form = new FormData()
  form.append('company_name', companyName)
  if (sector) form.append('sector', sector)
  files.forEach((f) => form.append('files', f))
  const { data } = await api.post('/api/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

/** Start the analysis pipeline. Returns ws_url. */
export async function startAnalysis(analysisId) {
  const { data } = await api.post(`/api/analyze/${analysisId}`)
  return data
}

/** Poll analysis status and results. */
export async function getAnalysis(analysisId) {
  const { data } = await api.get(`/api/analysis/${analysisId}`)
  return data
}

/** Get all 18 agents. */
export async function getAgents() {
  const { data } = await api.get('/api/agents')
  return data
}

/** Get demo scenarios. */
export async function getDemoScenarios() {
  const { data } = await api.get('/api/demo/scenarios')
  return data
}

/** Run a demo scenario. Returns { analysis_id, message, scenario }. */
export async function runDemoScenario(scenarioKey) {
  const { data } = await api.post(`/api/demo/run/${scenarioKey}`)
  return data
}

/** Run Monte Carlo stress test for an analysis. */
export async function runStressTest(analysisId) {
  const { data } = await api.post(`/api/stress/${analysisId}`)
  return data
}

/** Run what-if scenarios for an analysis. */
export async function runWhatIfScenarios(analysisId) {
  const { data } = await api.post(`/api/whatif/${analysisId}`)
  return data
}

/** Get full CAM download URL. */
export function getCAMDocxUrl(analysisId) {
  return `${api.defaults.baseURL}/api/cam/${analysisId}/docx`
}

export function getCAMPdfUrl(analysisId) {
  return `${api.defaults.baseURL}/api/cam/${analysisId}/pdf`
}

export default api
