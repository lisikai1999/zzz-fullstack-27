import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000
})

export const getDashboardOverview = () => api.get('/dashboard/overview')
export const getTexts = (params) => api.get('/texts', { params })
export const triggerSentimentAnalysis = () => api.post('/sentiment/analyze-all')
export const triggerClustering = (params) => api.post('/topics/cluster', { params })
export const getPropagationGraph = (rootId) => api.get('/propagation/graph', { params: { root_id: rootId } })
export const getKeyNodes = (topN = 10) => api.get('/propagation/key-nodes', { params: { top_n: topN } })
export const getAlerts = () => api.get('/trends/alerts')
export const checkAlerts = () => api.post('/trends/check-alerts')

export default api
