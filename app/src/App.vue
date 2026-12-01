<script setup>
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <div class="app">
    <header class="site-header">
      <h1>HMAC API Simulator</h1>
      <span>Simulador de assinaturas</span>
    </header>

    <div class="layout">
      <aside class="sidebar">
        <nav aria-label="Menu principal">
          <span class="nav-title">Navegação</span>
          <RouterLink to="/">Início</RouterLink>
          <RouterLink to="/hmac-sha256">HMAC-SHA256</RouterLink>
          <RouterLink to="/autenticacao-api-key">API Key</RouterLink>
          <RouterLink to="/verificar-senha">Verificar senha vazada</RouterLink>
        </nav>
      </aside>

      <main class="content">
        <RouterView v-slot="{ Component }">
          <KeepAlive>
            <component :is="Component" />
          </KeepAlive>
        </RouterView>
      </main>
    </div>

    <footer>HMAC API Simulator — Daniel Muniz</footer>
  </div>
</template>
