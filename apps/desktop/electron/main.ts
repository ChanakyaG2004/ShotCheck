import { app, BrowserWindow, ipcMain } from 'electron';
import path from 'node:path';

let window: BrowserWindow | null = null;
const devUrl = 'http://127.0.0.1:5173';

function createWindow(): void {
  window = new BrowserWindow({
    width: 1220, height: 820, minWidth: 800, minHeight: 600,
    title: 'ShotCheck', backgroundColor: '#f6f5f2',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true, nodeIntegration: false, sandbox: true,
    },
  });
  window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  window.webContents.on('will-navigate', (event) => event.preventDefault());
  window.webContents.session.setPermissionRequestHandler((_contents, _permission, callback) => callback(false));
  ipcMain.removeHandler('desktop:config');
  ipcMain.handle('desktop:config', (event) => {
    if (event.sender !== window?.webContents || event.senderFrame !== window.webContents.mainFrame) {
      throw new Error('Untrusted caller');
    }
    return { baseUrl: 'http://127.0.0.1:8765', token: '' };
  });
  void window.loadURL(devUrl);
}

void app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());
