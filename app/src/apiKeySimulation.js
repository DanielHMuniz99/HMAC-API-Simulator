const METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']
const AUTH_METHODS = ['header', 'query', 'bearer']
const HEADER_NAME = /^[!#$%&'*+.^_`|~0-9A-Za-z-]+$/
const BEARER_TOKEN = /^[A-Za-z0-9\-._~+/]+=*$/

export function simulateApiKeyRequest({ apiKey, authMethod, headerName, endpoint, method, body }) {
  if (!apiKey || !apiKey.trim()) {
    throw new Error('Informe uma API Key para gerar a simulação.')
  }
  if (apiKey !== apiKey.trim() || /[\x00-\x1f\x7f]/.test(apiKey)) {
    throw new Error('A API Key não pode conter caracteres de controle ou espaços nas extremidades.')
  }
  if (!AUTH_METHODS.includes(authMethod) || !METHODS.includes(method)) {
    throw new Error('Selecione um método de autenticação e um método HTTP válidos.')
  }

  let url
  try {
    url = new URL(endpoint.trim())
  } catch {
    throw new Error('Informe um endpoint válido com http:// ou https://.')
  }
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.hash) {
    throw new Error('Use um endpoint HTTP ou HTTPS sem credenciais ou fragmento (#).')
  }

  let formattedBody = null
  if (method !== 'GET' && body.trim()) {
    try {
      formattedBody = JSON.stringify(JSON.parse(body), null, 2)
    } catch {
      throw new Error('O corpo informado não é um JSON válido.')
    }
  }

  const headers = {}
  if (authMethod === 'header') {
    if (!HEADER_NAME.test(headerName)) {
      throw new Error('Informe um nome de header válido, sem espaços ou caracteres especiais inválidos.')
    }
    if (/[^\x20-\x7e]/.test(apiKey)) {
      throw new Error('No modo Header, a API Key deve conter apenas caracteres ASCII imprimíveis.')
    }
    if (formattedBody !== null && headerName.toLowerCase() === 'content-type') {
      throw new Error('Use outro nome para o header: Content-Type é usado pelo corpo JSON.')
    }
    Object.defineProperty(headers, headerName, { value: apiKey, enumerable: true })
  } else if (authMethod === 'query') {
    url.searchParams.set('api_key', apiKey)
  } else {
    if (!BEARER_TOKEN.test(apiKey)) {
      throw new Error('Para Bearer Token, use letras, números ou os caracteres - . _ ~ + / e = no final.')
    }
    headers.Authorization = `Bearer ${apiKey}`
  }

  if (formattedBody !== null) {
    headers['Content-Type'] = 'application/json'
  }

  return {
    url: url.toString(),
    method,
    headers: JSON.stringify(headers, null, 2),
    body: formattedBody,
  }
}
