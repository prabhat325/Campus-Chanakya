/**
 * Central API client for Campus Chanakya React frontend.
 * Uses VITE_API_BASE_URL when configured, defaulting to http://127.0.0.1:8000/api.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';
const TOKEN_KEY = 'cc_access_token';
const USER_KEY = 'cc_user';

let onUnauthorized = null;

export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setStoredAuth(token, user) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearStoredAuth() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export async function apiRequest(path, options = {}) {
  const token = getStoredToken();
  const headers = {
    ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    clearStoredAuth();
    if (onUnauthorized && !path.startsWith('/auth/login')) {
      onUnauthorized();
    }
  }

  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    if (typeof data === 'object' && data !== null && data.detail) {
      if (Array.isArray(data.detail)) {
        message = data.detail.map((item) => item.msg || JSON.stringify(item)).join(', ');
      } else if (typeof data.detail === 'string') {
        message = data.detail;
      } else {
        message = JSON.stringify(data.detail);
      }
    }
    throw new Error(message);
  }

  return data;
}
