import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const fetchHealth = () => api.get('/health').then(r => r.data)
export const fetchStats = () => api.get('/stats').then(r => r.data)
export const fetchOverview = () => api.get('/overview').then(r => r.data)
export const fetchEntities = () => api.get('/entities').then(r => r.data)
export const fetchKeywords = () => api.get('/keywords').then(r => r.data)
export const fetchTopics = () => api.get('/topics').then(r => r.data)
export const fetchTopicDetail = (id) => api.get(`/topics/${id}`).then(r => r.data)
export const analyzeText = (text) => api.post('/analyze', { text }).then(r => r.data)
