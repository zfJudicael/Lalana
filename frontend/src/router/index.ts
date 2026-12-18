import { createRouter, createWebHistory } from 'vue-router'
import Home from '../pages/Home.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home,
    },
     {
      path: '/chat',
      name: 'chat',
      component: ()=> import('@/pages/Chat.vue'),
      children: [
        {
          path: '',
          name: 'chat-index',
          component: ()=> import('@/pages/ChatNew.vue'),
        },
        {
          path: 'new',
          name: 'chat-new',
          component: ()=> import('@/pages/ChatNew.vue'),
        },
        {
          path: ':id',
          name: 'conversation',
          component: ()=> import('@/pages/Conversation.vue'),
        }
      ]
    }
  ],
})

export default router
