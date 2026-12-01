export async function hashPassword(password) {
  if (!globalThis.crypto?.subtle) {
    throw new Error('A verificação exige um navegador com criptografia disponível em um contexto seguro.')
  }
  const hash = await globalThis.crypto.subtle.digest('SHA-1', new TextEncoder().encode(password))
  return Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, '0')).join('').toUpperCase()
}

export function findPasswordCount(hashes, suffix) {
  if (typeof hashes !== 'string' || !/^[0-9A-F]{35}$/.test(suffix)) {
    throw new Error('Resposta inválida do serviço de senhas vazadas.')
  }
  const lines = hashes.split(/\r?\n/)
  if (lines.at(-1) === '') lines.pop()
  if (!lines.length) {
    throw new Error('Resposta inválida do serviço de senhas vazadas.')
  }

  let count = 0
  for (const line of lines) {
    const match = /^([0-9A-F]{35}):(\d+)$/i.exec(line)
    if (!match || !Number.isSafeInteger(Number(match[2]))) {
      throw new Error('Resposta inválida do serviço de senhas vazadas.')
    }
    if (match[1].toUpperCase() === suffix) {
      count = Number(match[2])
    }
  }
  return count
}
