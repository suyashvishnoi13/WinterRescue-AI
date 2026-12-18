import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 180000
})

export const getDashboard = async () =>
  (await api.get('/dashboard/overview')).data

export const getInventory = async () =>
  (await api.get('/inventory/summary')).data

export const refreshPriority = async () =>
  (await api.post('/priority/refresh')).data

export const allocateShelters = async () =>
  (await api.post('/allocation/run')).data

export const allocateInventory = async () =>
  (await api.post('/inventory/allocate')).data

export const optimizeRoutes = async () =>
  (await api.post('/routing/optimize')).data

export const comparePriority = async () =>
  (await api.get('/priority/compare')).data

export const generateSimulation = async () =>
  (await api.post('/simulation/generate', null, {
    params: {
      requests: 500,
      shelters: 20,
      volunteers: 50,
      seed: 42
    }
  })).data

export const askAgent = async question =>
  (await api.post('/agent/chat', { question })).data

export const generateReport = async () =>
  (await api.get('/agent/report')).data

export const getAgentHealth = async () =>
  (await api.get('/agent/health')).data

export const listShelters = async () =>
  (await api.get('/shelters/')).data

export const registerShelter = async data =>
  (await api.post('/shelters/', data)).data

export const updateShelter = async (id, data) =>
  (await api.patch(`/admin/shelters/${id}`, data)).data

export const restockResource = async data =>
  (await api.post('/inventory/restock', data)).data

export const listVolunteers = async () =>
  (await api.get('/volunteers/')).data

export const registerVolunteer = async data =>
  (await api.post('/volunteers/', data)).data

export const updateVolunteer = async (id, available) =>
  (await api.patch(`/volunteers/${id}/availability`, null, {
    params: { available }
  })).data

export const reportEmergency = async data =>
  (await api.post('/admin/report', data)).data

export const trackEmergency = async id =>
  (await api.get(`/requests/${id}`)).data

export const listInventory = async () =>
  (await api.get('/inventory/')).data

export const getBenchmarkResults = async () =>
  (await api.get('/benchmark/results')).data

export const getAPIPerformance = async () =>
  (await api.get('/benchmark/api-performance')).data
