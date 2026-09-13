export interface BackendConfig { baseUrl: string; token: string }

let configPromise: Promise<BackendConfig> | undefined;
export function getConfig(): Promise<BackendConfig> {
  configPromise ??= window.shotcheck.getBackendConfig();
  return configPromise;
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const { baseUrl, token } = await getConfig();
  const response = await fetch(`${baseUrl}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...init?.headers },
    signal: init?.signal ?? AbortSignal.timeout(30000),
  });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json() as Promise<T>;
}
