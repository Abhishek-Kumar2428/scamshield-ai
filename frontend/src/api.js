// All calls to the backend live here. The address can be changed with VITE_API_URL.
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const GENERIC_ERROR = 'Something went wrong. Please try again.';
const OFFLINE_ERROR = 'Cannot reach the server. Make sure the backend is running, then try again.';

async function request(path, options) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw Object.assign(new Error(OFFLINE_ERROR), { code: 'offline' });
  }
  let body = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }
  if (!response.ok) {
    // The server always answers errors as {"error": {"code", "message"}}
    const info = (body && body.error) || {};
    throw Object.assign(new Error(info.message || GENERIC_ERROR), { code: info.code || 'server_error' });
  }
  return body;
}

export function generateAll({ text, inputType, language, displayLanguage }) {
  return request('/generate/all', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, input_type: inputType, language, display_language: displayLanguage }),
  });
}

export function uploadScreenshot(file, language) {
  const form = new FormData();
  form.append('file', file);
  form.append('language', language);
  return request('/analyze/image', { method: 'POST', body: form });
}

export function generateReel({ text, language }) {
  return request('/generate/reel', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, input_type: 'text', language }),
  });
}
