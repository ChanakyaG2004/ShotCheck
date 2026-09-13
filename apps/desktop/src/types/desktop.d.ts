export {};

declare global {
  interface Window {
    shotcheck: {
      getBackendConfig(): Promise<{ baseUrl: string; token: string }>;
    };
  }
}
