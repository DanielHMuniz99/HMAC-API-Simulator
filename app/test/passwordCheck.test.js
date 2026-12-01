import test from 'node:test'
import assert from 'node:assert/strict'
import { createHash, webcrypto } from 'node:crypto'
import { findPasswordCount, hashPassword } from '../src/passwordCheck.js'

test('calcula o hash SHA-1 da senha em UTF-8 no cliente', async () => {
  if (!globalThis.crypto) globalThis.crypto = webcrypto
  const password = 'exemplo fictício'
  const expected = createHash('sha1').update(password, 'utf8').digest('hex').toUpperCase()
  assert.equal(await hashPassword(password), expected)
})

test('encontra ocorrências e ignora registros de preenchimento com contagem zero', () => {
  const suffix = 'A'.repeat(35)
  const other = 'B'.repeat(35)
  assert.equal(findPasswordCount(`${other}:3\r\n${suffix}:42\r\n`, suffix), 42)
  assert.equal(findPasswordCount(`${other}:3\r\n${suffix}:0\r\n`, suffix), 0)
  assert.equal(findPasswordCount(`${other}:3\n`, suffix), 0)
})

test('não informa ausência em respostas inválidas', () => {
  const suffix = 'A'.repeat(35)
  for (const response of ['', 'inválido', `${suffix}:1\nlinha inválida`, `${suffix}:9007199254740992`]) {
    assert.throws(() => findPasswordCount(response, suffix), /Resposta inválida/)
  }
})
