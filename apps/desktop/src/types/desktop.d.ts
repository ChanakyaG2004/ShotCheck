export {};

declare global {
  interface Window {
    shotcheck: {
      selectFolder(): Promise<string | null>;
      getBackendConfig(): Promise<{ baseUrl: string; token: string }>;
    };
  }
}
