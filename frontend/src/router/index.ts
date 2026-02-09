import { createRouter, createWebHistory } from 'vue-router'
import SetupView from '@/views/SetupView.vue'
import StreamView from '@/views/StreamView.vue'

const routes = [
  {
    path: '/',
    name: 'Setup',
    component: SetupView,
  },
  {
    path: '/stream/:streamId',
    name: 'Stream',
    component: StreamView,
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
