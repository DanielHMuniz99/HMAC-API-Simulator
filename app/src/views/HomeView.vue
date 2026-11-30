<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <section class="home card" aria-labelledby="home-title">
    <h2 id="home-title">Bem-vindo ao HMAC API Simulator</h2>
    <p>
      Explore como assinar requisições com HMAC-SHA256 ou simular a autenticação por API Key.
    </p>
    <p>Escolha uma ferramenta no menu lateral para começar.</p>
    <RouterLink class="home-link" to="/hmac-sha256">Abrir HMAC-SHA256</RouterLink>
  </section>
</template>
