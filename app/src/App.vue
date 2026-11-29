<script setup>
import { ref } from 'vue'

const apiKey = ref('api_123456')
const method = ref('POST')
const endpoint = ref('/api/payment')
const secret = ref('my-super-secret')
const body = ref('{\n    "amount": 100,\n    "currency": "BRL"\n}')
const signature = ref('Waiting for request...')
const generating = ref(false)

async function generateSignature() {
  generating.value = true
  signature.value = 'Generating JWT...'

  try {
    const csrfResponse = await fetch('/api/csrf')
    if (!csrfResponse.ok) {
      throw new Error('Não foi possível obter o token de segurança.')
    }
    const { csrfToken } = await csrfResponse.json()

    const response = await fetch('/api/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken,
      },
      body: JSON.stringify({
        apiKey: apiKey.value,
        method: method.value,
        endpoint: endpoint.value,
        secret: secret.value,
        body: body.value,
      }),
    })

    if (!response.ok) {
      throw new Error(`O servidor retornou o erro ${response.status}.`)
    }
    const data = await response.json()
    signature.value = data.jwt
  } catch (error) {
    console.error('Erro ao gerar JWT:', error)
    signature.value = 'Erro ao gerar JWT. Verifique se a API Django está em execução.'
  } finally {
    generating.value = false
  }
}
</script>

<template>
  <header>
    <div class="container">
      <h1>HMAC API Simulator</h1>
      <span>HMAC-SHA256</span>
    </div>
  </header>

  <main>
    <div class="container">
      <div class="grid">
        <section class="card" aria-labelledby="request-title">
          <h2 id="request-title">API Request</h2>
          <form @submit.prevent="generateSignature">
            <div class="field">
              <label for="apiKey">API Key</label>
              <input id="apiKey" v-model="apiKey" type="text" placeholder="e.g. api_123456">
            </div>
            <div class="field">
              <label for="method">Endpoint</label>
              <div class="endpoint">
                <select id="method" v-model="method">
                  <option>POST</option>
                  <option>GET</option>
                  <option>PUT</option>
                  <option>DELETE</option>
                </select>
                <input id="endpoint" v-model="endpoint" type="text" aria-label="Endpoint path">
              </div>
            </div>
            <div class="field">
              <label for="secret">Secret</label>
              <input id="secret" v-model="secret" type="password" placeholder="Your secret key">
            </div>
            <div class="field">
              <label for="body">Request Body</label>
              <textarea id="body" v-model="body"></textarea>
            </div>
            <button type="submit" :disabled="generating">Generate HMAC Signature</button>
          </form>
        </section>

        <section class="card" aria-labelledby="result-title">
          <h2 id="result-title">Signature</h2>
          <div class="signature">
            <label for="signature">Generated HMAC</label>
            <pre id="signature" aria-live="polite">{{ signature }}</pre>
          </div>
          <div class="info">
            <strong>How it works</strong>
            <p>The signature is generated using <code>HMAC-SHA256</code>.</p>
            <p>The server and client share a secret key. The request data is combined with this secret to generate a unique signature.</p>
            <p>If someone modifies the request body, the generated signature will no longer match.</p>
          </div>
        </section>
      </div>
    </div>
  </main>

  <footer>HMAC API Simulator — Daniel Muniz</footer>
</template>
