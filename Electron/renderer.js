window.addEventListener('DOMContentLoaded', () => {
  const button = document.querySelector('.execute')
  const status = document.querySelector('#status')
  const output = document.querySelector('#output')

  button.addEventListener('click', async () => {
    const producto = document.querySelector("input[name='productoBuscado']").value.trim()
    if (!producto) {
      status.textContent = 'Escribe un producto para iniciar la búsqueda.'
      return
    }

    const input = {
      producto,
      codigoPostal: document.querySelector("input[name='codigoPostal']").value.trim(),
      latitud: document.querySelector("input[name='latitud']").value.trim(),
      longitud: document.querySelector("input[name='longitud']").value.trim()
    }

    button.disabled = true
    output.textContent = ''
    status.textContent = 'Buscando en Wallapop y eBay…'
    try {
      const result = await window.scraper.runSearch(input)
      status.textContent = result.warning
        ? 'Búsqueda finalizada con avisos.'
        : 'Búsqueda finalizada.'
      output.textContent = [result.output, result.warning].filter(Boolean).join('\n\n')
    } catch (error) {
      status.textContent = 'La búsqueda no pudo completarse.'
      output.textContent = error.message
    } finally {
      button.disabled = false
    }
  })
})
