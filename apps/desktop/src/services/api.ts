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
  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null);
    const detail = body && typeof body === 'object' && 'detail' in body ? body.detail : null;
    throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
