const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('scraper', {
  runSearch: input => ipcRenderer.invoke('run-search', input)
})
