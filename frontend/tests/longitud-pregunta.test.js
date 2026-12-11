import assert from 'node:assert/strict'
import test from 'node:test'
import {
  consultarAsistente,
  longitudPregunta,
  preguntaTieneLongitudValida,
} from '../src/api/cliente.js'

test('cuenta los caracteres después de quitar los espacios exteriores', () => {
  assert.equal(longitudPregunta('  foto 📷  '), 6)
  assert.equal(longitudPregunta('📷'.repeat(251)), 251)
})

test('aplica los mismos límites a letras y emojis', () => {
  for (const caracter of ['a', '📷']) {
    for (const [cantidad, valido] of [[2, false], [3, true], [500, true], [501, false]]) {
      assert.equal(preguntaTieneLongitudValida(longitudPregunta(caracter.repeat(cantidad))), valido)
    }
  }
})

test('envía al backend una pregunta de 251 emojis y rechaza 501 antes de llamar', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => ({
    ok: true,
    json: async () => ({ respuesta: 'Respuesta simulada', fuentes: [] }),
  }))
  const pregunta = '📷'.repeat(251)
  await consultarAsistente(pregunta, 'prueba-unicode')
  assert.equal(JSON.parse(fetch.mock.calls[0].arguments[1].body).pregunta, pregunta)
  await assert.rejects(consultarAsistente('📷'.repeat(501), 'prueba-unicode'), /500 caracteres/)
  assert.equal(fetch.mock.callCount(), 1)
})
