import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Dashboard', component: () => import('@/views/Dashboard.vue') },
  { path: '/taxonomy', name: 'Taxonomy', component: () => import('@/views/TaxonomyConfig.vue') },
  { path: '/questions', name: 'Questions', component: () => import('@/views/Questions.vue') },
  { path: '/questions/new', name: 'QuestionNew', component: () => import('@/views/QuestionForm.vue') },
  { path: '/questions/:id/edit', name: 'QuestionEdit', component: () => import('@/views/QuestionForm.vue') },
  { path: '/practice', name: 'PracticeConfig', component: () => import('@/views/PracticeConfig.vue') },
  { path: '/practice/:sessionId', name: 'Practice', component: () => import('@/views/Practice.vue') },
  { path: '/exams', name: 'Exams', component: () => import('@/views/Exams.vue') },
  { path: '/exams/:recordId/take', name: 'ExamTake', component: () => import('@/views/ExamTake.vue') },
  { path: '/exams/:recordId/result', name: 'ExamResult', component: () => import('@/views/ExamResult.vue') },
  { path: '/wrong-book', name: 'WrongBook', component: () => import('@/views/WrongBook.vue') },
  { path: '/statistics', name: 'Statistics', component: () => import('@/views/Statistics.vue') },
  { path: '/settings', name: 'Settings', component: () => import('@/views/Settings.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
