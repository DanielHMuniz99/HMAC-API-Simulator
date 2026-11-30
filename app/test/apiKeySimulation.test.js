import test from 'node:test'
import assert from 'node:assert/strict'
import { simulateApiKeyRequest } from '../src/apiKeySimulation.js'

const request = {
  apiKey: 'chave-exemplo',
  authMethod: 'header',
  headerName: 'X-API-Key',
  endpoint: 'https://api.exemplo.com/v1?pagina=1',
  method: 'GET',
  body: '',
}

test('monta header personalizado e corpo JSON para POST', () => {
  const result = simulateApiKeyRequest({
    ...request, headerName: 'X-Chave', method: 'POST', body: '{"valor":1}',
  })
  assert.equal(result.url, request.endpoint)
  assert.equal(result.method, 'POST')
  assert.deepEqual(JSON.parse(result.headers), {
    'X-Chave': 'chave-exemplo',
    'Content-Type': 'application/json',
  })
  assert.deepEqual(JSON.parse(result.body), { valor: 1 })
})

test('codifica a chave na query e preserva os demais parâmetros', () => {
  const result = simulateApiKeyRequest({
    ...request, authMethod: 'query', apiKey: 'chave +&?', endpoint: `${request.endpoint}&api_key=antiga`,
  })
  const url = new URL(result.url)
  assert.equal(url.searchParams.get('pagina'), '1')
  assert.deepEqual(url.searchParams.getAll('api_key'), ['chave +&?'])
  assert.deepEqual(JSON.parse(result.headers), {})
})

test('envia Bearer em Authorization e ignora corpo para GET', () => {
  const result = simulateApiKeyRequest({ ...request, authMethod: 'bearer', body: 'não é JSON' })
  assert.deepEqual(JSON.parse(result.headers), { Authorization: 'Bearer chave-exemplo' })
  assert.equal(result.body, null)
})

test('rejeita entrada inválida sem gerar uma representação', () => {
  const invalidCases = [
    [{ apiKey: '' }, /Informe uma API Key/],
    [{ apiKey: 'chave\ninjetada' }, /caracteres de controle/],
    [{ headerName: 'X-Key\nOutro' }, /nome de header válido/],
    [{ authMethod: 'bearer', apiKey: 'chave com espaços' }, /Bearer Token/],
    [{ endpoint: 'não é uma URL' }, /endpoint válido/],
    [{ endpoint: 'https://usuario:senha@api.exemplo.com/' }, /sem credenciais/],
    [{ endpoint: 'https://api.exemplo.com/#fragmento' }, /fragmento/],
    [{ method: 'PATCH', body: '{' }, /JSON válido/],
    [{ method: 'POST', body: '{}', headerName: 'content-type' }, /Content-Type/],
  ]
  for (const [changes, message] of invalidCases) {
    assert.throws(() => simulateApiKeyRequest({ ...request, ...changes }), message)
  }
})
