<script setup>
import { onDeactivated, ref, watch } from 'vue'
import { findPasswordCount, hashPassword } from '../passwordCheck.js'

const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const result = ref(null)
const error = ref('')

watch(password, () => {
  result.value = null
  error.value = ''
})

onDeactivated(() => {
  password.value = ''
  showPassword.value = false
})

async function checkPassword() {
  if (!password.value) {
    error.value = 'Informe uma senha para realizar a verificação.'
    return
  }

  loading.value = true
  error.value = ''
  result.value = null
  const value = password.value
  password.value = ''
  showPassword.value = false
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 15000)

  try {
    const hash = await hashPassword(value)
    const csrfResponse = await fetch('/api/csrf', { cache: 'no-store', signal: controller.signal })
    if (!csrfResponse.ok) {
      throw new Error('Não foi possível preparar a consulta. Verifique se a API Django está ativa.')
    }
    const { csrfToken } = await csrfResponse.json()
    const response = await fetch('/api/password-range', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
      body: JSON.stringify({ prefix: hash.slice(0, 5) }),
      cache: 'no-store',
      signal: controller.signal,
    })
    if (response.status === 429) {
      throw new Error('Limite global de uma consulta por segundo atingido. Aguarde e informe a senha novamente.')
    }
    if (!response.ok) {
      throw new Error('Não foi possível consultar o serviço de senhas vazadas. Tente novamente.')
    }
    const data = await response.json()
    result.value = findPasswordCount(data.hashes, hash.slice(5))
  } catch (requestError) {
    if (requestError.name === 'AbortError') {
      error.value = 'A consulta demorou demais. Tente novamente.'
    } else if (requestError instanceof TypeError || requestError instanceof SyntaxError) {
      error.value = 'Não foi possível concluir a consulta. Verifique a conexão e tente novamente.'
    } else {
      error.value = requestError.message
    }
  } finally {
    clearTimeout(timeout)
    loading.value = false
  }
}
</script>

<template>
  <div class="password-page">
    <div class="page-heading api-key-heading">
      <span class="eyebrow">VERIFICAÇÃO DE SEGURANÇA</span>
      <h2>Verificar senha vazada</h2>
      <p>Consulte se uma senha aparece na base de senhas expostas do Pwned Passwords.</p>
    </div>

    <div class="api-key-grid">
      <section class="card simulator-card" aria-labelledby="password-title">
        <div class="section-heading">
          <h3 id="password-title">Consultar senha</h3>
          <p>O cálculo é feito no navegador; apenas um prefixo do hash é enviado para a consulta.</p>
        </div>
        <form novalidate @submit.prevent="checkPassword">
          <div class="field">
            <label for="password-value">Senha</label>
            <div class="key-input">
              <input id="password-value" v-model="password" :type="showPassword ? 'text' : 'password'"
                placeholder="Informe a senha" autocomplete="off" spellcheck="false" :disabled="loading">
              <button type="button" class="visibility-button" :aria-pressed="showPassword"
                :disabled="loading" @click="showPassword = !showPassword">
                {{ showPassword ? 'Ocultar' : 'Mostrar' }}
              </button>
            </div>
            <p class="field-help">O campo é limpo ao iniciar a consulta. A senha não é enviada ao servidor.</p>
              <p class="field-help">Limite compartilhado: uma consulta por segundo.</p>
          </div>
          <p v-if="error" class="form-error" role="alert">{{ error }}</p>
          <button type="submit" class="generate-button" :disabled="loading">
            {{ loading ? 'Verificando...' : 'Verificar senha' }}
          </button>
        </form>
      </section>

      <section class="card simulator-card" aria-labelledby="password-result-title">
        <div class="section-heading">
          <h3 id="password-result-title">Resultado da verificação</h3>
          <p>Resultado fornecido pela base Pwned Passwords.</p>
        </div>
        <div aria-live="polite">
          <div v-if="loading" class="result-empty">
            <p>Consultando a base de senhas vazadas...</p>
          </div>
          <div v-else-if="result !== null" class="password-result" :class="result > 0 ? 'is-exposed' : 'is-not-found'">
            <h4>{{ result > 0 ? 'Senha encontrada em vazamentos' : 'Senha não encontrada na base' }}</h4>
            <p v-if="result > 0">
              Esta senha aparece {{ result.toLocaleString('pt-BR') }} {{ result === 1 ? 'vez' : 'vezes' }} na base.
              Se você a utiliza, altere-a e substitua-a também onde foi reutilizada.
            </p>
            <p v-else>Isso não garante que a senha seja segura ou que nunca tenha sido exposta.</p>
          </div>
          <div v-else class="result-empty">
            <span aria-hidden="true">⌕</span>
            <p>Informe uma senha e clique em verificar para visualizar o resultado.</p>
          </div>
        </div>
      </section>
    </div>

    <section class="card methods-card" aria-labelledby="privacy-title">
      <h3 id="privacy-title">Como sua privacidade é protegida</h3>
      <div class="method-explanations">
        <div><h4>1. Hash local</h4><p>O navegador calcula o SHA-1 da senha sem enviá-la ao servidor.</p></div>
        <div><h4>2. Consulta por prefixo</h4><p>O Django envia apenas os cinco primeiros caracteres do hash ao Pwned Passwords.</p></div>
        <div><h4>3. Comparação local</h4><p>O navegador compara o restante do hash com os resultados recebidos.</p></div>
      </div>
      <p class="security-notice">
        <strong>Importante:</strong> o serviço recebe o prefixo do hash e metadados da conexão.
        A consulta reduz a exposição, mas não garante privacidade absoluta. SHA-1 é usado para
        consultar essa base, não para armazenar senhas.
      </p>
    </section>
  </div>
</template>
