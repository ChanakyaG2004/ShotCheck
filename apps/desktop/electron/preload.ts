import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('shotcheck', {
  getBackendConfig: (): Promise<{ baseUrl: string; token: string }> => ipcRenderer.invoke('desktop:config'),
});
