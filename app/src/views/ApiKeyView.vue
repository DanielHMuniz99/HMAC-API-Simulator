<script setup>
import { computed, ref, watch } from 'vue'
import { simulateApiKeyRequest } from '../apiKeySimulation.js'

const apiKey = ref('')
const showKey = ref(false)
const authMethod = ref('header')
const headerName = ref('X-API-Key')
const endpoint = ref('https://api.exemplo.com/v1/recursos')
const method = ref('GET')
const body = ref('')
const result = ref(null)
const error = ref('')
const copyMessage = ref('')
const acceptsBody = computed(() => method.value !== 'GET')

watch([apiKey, authMethod, headerName, endpoint, method, body], () => {
  result.value = null
  error.value = ''
  copyMessage.value = ''
}, { flush: 'sync' })

function generate() {
  result.value = null
  error.value = ''
  copyMessage.value = ''
  try {
    result.value = simulateApiKeyRequest({
      apiKey: apiKey.value,
      authMethod: authMethod.value,
      headerName: headerName.value,
      endpoint: endpoint.value,
      method: method.value,
      body: body.value,
    })
  } catch (validationError) {
    error.value = validationError.message
  }
}

async function copy(value, label, successMessage) {
  try {
    if (!navigator.clipboard?.writeText) {
      throw new Error('Área de transferência indisponível.')
    }
    await navigator.clipboard.writeText(value)
    copyMessage.value = successMessage
  } catch {
    copyMessage.value = `Não foi possível copiar ${label.toLowerCase()}. Selecione e copie o conteúdo manualmente.`
  }
}
</script>

<template>
  <div class="api-key-page">
    <div class="page-heading api-key-heading">
      <span class="eyebrow">SIMULADOR DE AUTENTICAÇÃO</span>
      <h2>Autenticação por API Key</h2>
      <p>Compare três formas de enviar uma chave e visualize a requisição sem executá-la.</p>
    </div>

    <div class="api-key-grid">
      <section class="card simulator-card" aria-labelledby="config-title">
        <div class="section-heading">
          <h3 id="config-title">Configurar requisição</h3>
          <p>Os dados ficam apenas nesta página. Nenhuma requisição é enviada ao endpoint.</p>
        </div>
        <form novalidate @submit.prevent="generate">
          <div class="field">
            <label for="key-value">API Key</label>
            <div class="key-input">
              <input id="key-value" v-model="apiKey" :type="showKey ? 'text' : 'password'"
                placeholder="Informe uma chave de exemplo" autocomplete="off" spellcheck="false">
              <button type="button" class="visibility-button" :aria-pressed="showKey" @click="showKey = !showKey">
                {{ showKey ? 'Ocultar' : 'Mostrar' }}
              </button>
            </div>
            <p class="field-help">Use uma chave fictícia. O resultado exibirá a chave em texto.</p>
          </div>

          <div class="field">
            <label for="auth-method">Enviar API Key por</label>
            <select id="auth-method" v-model="authMethod">
              <option value="header">Header personalizado</option>
              <option value="query">Query String</option>
              <option value="bearer">Bearer Token</option>
            </select>
          </div>

          <div v-if="authMethod === 'header'" class="field">
            <label for="header-name">Nome do header</label>
            <input id="header-name" v-model="headerName" type="text" placeholder="X-API-Key" spellcheck="false">
          </div>

          <div class="request-fields">
            <div class="field">
              <label for="http-method">Método HTTP</label>
              <select id="http-method" v-model="method">
                <option>GET</option>
                <option>POST</option>
                <option>PUT</option>
                <option>PATCH</option>
                <option>DELETE</option>
              </select>
            </div>
            <div class="field">
              <label for="api-endpoint">Endpoint fictício</label>
              <input id="api-endpoint" v-model="endpoint" type="url" placeholder="https://api.exemplo.com/v1/recursos"
                spellcheck="false">
            </div>
          </div>

          <div v-if="acceptsBody" class="field">
            <label for="json-body">Corpo JSON <span class="optional">(opcional)</span></label>
            <textarea id="json-body" v-model="body" placeholder='{"nome": "Exemplo"}' spellcheck="false"></textarea>
          </div>
          <p v-else class="field-help body-help">O método GET não utiliza corpo nesta simulação.</p>

          <p v-if="error" class="form-error" role="alert">{{ error }}</p>
          <button type="submit" class="generate-button">Gerar representação</button>
        </form>
      </section>

      <section class="card simulator-card result-card" aria-labelledby="result-title">
        <div class="section-heading">
          <div class="result-heading">
            <h3 id="result-title">Representação da requisição</h3>
            <span class="simulation-badge">SIMULAÇÃO LOCAL</span>
          </div>
          <p>Confira os dados montados antes de copiar.</p>
        </div>

        <div v-if="result" class="result-blocks">
          <p class="result-warning">A chave pode aparecer nos dados abaixo e no conteúdo copiado.</p>
          <div class="result-block">
            <div class="result-label"><h4>URL final</h4><button type="button" class="copy-button" @click="copy(result.url, 'URL', 'URL copiada.')">Copiar URL</button></div>
            <pre><code>{{ result.url }}</code></pre>
          </div>
          <div class="result-block">
            <div class="result-label"><h4>Método HTTP</h4></div>
            <pre><code>{{ result.method }}</code></pre>
          </div>
          <div class="result-block">
            <div class="result-label"><h4>Headers</h4><button type="button" class="copy-button" @click="copy(result.headers, 'Headers', 'Headers copiados.')">Copiar headers</button></div>
            <pre><code>{{ result.headers }}</code></pre>
          </div>
          <div class="result-block">
            <div class="result-label"><h4>Corpo</h4><button type="button" class="copy-button" :disabled="result.body === null" @click="copy(result.body, 'Corpo', 'Corpo copiado.')">Copiar corpo</button></div>
            <pre><code>{{ result.body === null ? 'Não informado' : result.body }}</code></pre>
          </div>
          <p class="copy-message" role="status">{{ copyMessage }}</p>
        </div>
        <div v-else class="result-empty">
          <span aria-hidden="true">{ }</span>
          <p>Preencha os campos e gere a representação para visualizar o resultado.</p>
        </div>
      </section>
    </div>

    <section class="card methods-card" aria-labelledby="methods-title">
      <h3 id="methods-title">Como cada método funciona</h3>
      <div class="method-explanations">
        <div><h4>Header personalizado</h4><p>Envia a chave em um header, como <code>X-API-Key</code>, separado da URL.</p></div>
        <div><h4>Query String</h4><p>Adiciona <code>api_key</code> à URL. É simples, mas expõe a chave em mais lugares.</p></div>
        <div><h4>Bearer Token</h4><p>Usa o esquema <code>Authorization: Bearer</code>. Uma API Key enviada assim não se torna um JWT.</p></div>
      </div>
      <p class="security-notice"><strong>Atenção:</strong> API Keys em query strings podem vazar por logs, histórico do navegador e ferramentas de observabilidade. Prefira headers em aplicações reais.</p>
    </section>
  </div>
</template>
