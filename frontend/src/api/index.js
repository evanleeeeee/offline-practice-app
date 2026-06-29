import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

export default api

export const getSubjects = () => api.get('/subjects')
export const createSubject = (data) => api.post('/subjects', data)
export const updateSubject = (id, data) => api.put(`/subjects/${id}`, data)
export const deleteSubject = (id) => api.delete(`/subjects/${id}`)
export const seedDefaultSubjects = () => api.post('/subjects/seed-defaults')
export const getCategories = (subjectId) => api.get(`/subjects/${subjectId}/categories`)
export const createCategory = (data) => api.post('/subjects/categories', data)
export const updateCategory = (id, data) => api.put(`/subjects/categories/${id}`, data)
export const deleteCategory = (id) => api.delete(`/subjects/categories/${id}`)

export const uploadAttachment = (file) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/attachments/upload', form)
}

export const getQuestions = (params) => api.get('/questions', { params })
export const getQuestion = (id) => api.get(`/questions/${id}`)
export const createQuestion = (data) => api.post('/questions', data)
export const updateQuestion = (id, data) => api.put(`/questions/${id}`, data)
export const deleteQuestion = (id) => api.delete(`/questions/${id}`)

export const downloadTemplate = () => api.get('/import/template', { responseType: 'blob' })
export const previewImport = (file) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/import/excel/preview', form)
}
export const confirmImport = (rows) => api.post('/import/excel/confirm', { rows })

export const startPractice = (data) => api.post('/practice/start', data)
export const submitPracticeAnswer = (sessionId, data) =>
  api.post(`/practice/${sessionId}/answer`, data)

export const startExam = (data) => api.post('/exams/start', data)
export const getExam = (id) => api.get(`/exams/${id}`)
export const submitExam = (id, data) => api.post(`/exams/${id}/submit`, data)
export const listExams = () => api.get('/exams')

export const getWrongBook = (params) => api.get('/wrong-book', { params })
export const markMastered = (id) => api.post(`/wrong-book/${id}/master`)

export const getStatistics = () => api.get('/statistics')

export const getAiSettings = () => api.get('/settings/ai')
export const updateAiSettings = (data) => api.put('/settings/ai', data)
export const testAiSettings = () => api.post('/settings/ai/test')
