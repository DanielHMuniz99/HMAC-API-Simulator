import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import HomeView from './views/HomeView.vue'
import HmacView from './views/HmacView.vue'
import ApiKeyView from './views/ApiKeyView.vue'
import PasswordCheckView from './views/PasswordCheckView.vue'
import './style.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomeView },
    { path: '/hmac-sha256', component: HmacView },
    { path: '/autenticacao-api-key', component: ApiKeyView },
    { path: '/verificar-senha', component: PasswordCheckView },
  ],
})

createApp(App).use(router).mount('#app')
