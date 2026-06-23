const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export interface RequestOptions extends RequestInit {
  timeout?: number;
}

export async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const { timeout = 90000, ...fetchOptions } = options;
  const controller = new AbortController();
  const id = setTimeout(() => controller.abort(), timeout);

  const token = localStorage.getItem('token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(fetchOptions.headers || {}),
  };

  try {
    const res = await fetch(`${BASE_URL}${endpoint}`, {
      ...fetchOptions,
      headers,
      signal: controller.signal,
    });
    clearTimeout(id);

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.message || data.error || data.detail || 'Request failed');
    }
    return data as T;
  } catch (err: any) {
    clearTimeout(id);
    if (err.name === 'AbortError') {
      throw new Error('Request timeout', { cause: err });
    }
    throw err;
  }
}
