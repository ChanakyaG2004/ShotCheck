import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('shotcheck', {
  selectFolder: (): Promise<string | null> => ipcRenderer.invoke('desktop:select-folder'),
  getBackendConfig: (): Promise<{ baseUrl: string; token: string }> => ipcRenderer.invoke('desktop:config'),
});
