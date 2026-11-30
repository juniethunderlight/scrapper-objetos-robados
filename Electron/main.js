const { app, BrowserWindow, ipcMain } = require('electron')
const { spawn } = require('child_process')
const path = require('path')

let searchRunning = false

function createWindow () {
  const win = new BrowserWindow({
    width: 800,
    height: 600,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  })
  win.loadFile(path.join(__dirname, 'index.html'))
}

ipcMain.handle('run-search', (_event, input) => {
  if (searchRunning) {
    throw new Error('Ya hay una búsqueda en curso.')
  }

  const values = input || {}
  const producto = typeof values.producto === 'string' ? values.producto.trim() : ''
  if (!producto) {
    throw new Error('Escribe un producto para iniciar la búsqueda.')
  }
  const texto = value => typeof value === 'string' ? value.trim() : ''

  searchRunning = true
  return new Promise((resolve, reject) => {
    const python = process.env.PYTHON || 'python'
    const args = [
      path.join(__dirname, 'app.py'),
      'main',
      producto,
      texto(values.codigoPostal),
      texto(values.latitud),
      texto(values.longitud)
    ]
    const processPython = spawn(python, args, {
      cwd: __dirname,
      windowsHide: true
    })

    let stdout = ''
    let stderr = ''
    processPython.stdout.setEncoding('utf8')
    processPython.stderr.setEncoding('utf8')
    processPython.stdout.on('data', data => { stdout += data })
    processPython.stderr.on('data', data => { stderr += data })
    processPython.on('error', error => {
      searchRunning = false
      reject(new Error(`No se pudo iniciar Python (${python}): ${error.message}`))
    })
    processPython.on('close', code => {
      searchRunning = false
      if (code === 0) {
        resolve({ output: stdout.trim(), warning: stderr.trim() })
      } else {
        reject(new Error(stderr.trim() || stdout.trim() || `Python terminó con código ${code}.`))
      }
    })
  })
})

app.whenReady().then(() => {
  createWindow()
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})
