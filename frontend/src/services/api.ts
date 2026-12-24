const KEY = "token";
export const session = {
  get: () => { try { return sessionStorage.getItem(KEY); } catch { return null; } },
  set: (token: string | null) => {
    try { token ? sessionStorage.setItem(KEY, token) : sessionStorage.removeItem(KEY); } catch { /* storage blocked */ }
  },
};

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

function authHeaders(): Record<string, string> {
  const token = session.get();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function api<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api/v1${path}`, {
    method: body === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && path !== "/auth/login") {
      session.set(null);
      window.dispatchEvent(new Event("unauthorized"));
    }
    throw new ApiError(response.status, payload?.error?.message ?? `request failed (${response.status})`);
  }
  return payload.data as T;
}

export async function downloadReport(path: string, filename: string): Promise<void> {
  const response = await fetch(`/api/v1${path}`, { headers: authHeaders() });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new ApiError(response.status, payload?.error?.message ?? `download failed (${response.status})`);
  }
  const text = await response.text();
  const blob = new Blob([text], { type: response.headers.get("content-type") ?? "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = Object.assign(document.createElement("a"), { href: url, download: filename });
  a.click();
  URL.revokeObjectURL(url);
}
