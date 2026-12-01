// File: api.js
// Description: Send requests to the storefront API and expose HTTP errors to callers.
// Author: NexusLocker project team (individual author unlisted)

// React to Flask API connection

export async function apiRequest(path, body = null, method = 'GET', extraHeaders = {}) {

  // Method to make calling the Flask API easier throughout react

  const response = await fetch(`/api${path}`, {
    method,
    headers: {
      ...(body ? { 'Content-Type': 'application/json' } : {}),
      ...extraHeaders,
    },
    body: body ? JSON.stringify(body) : null,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(data?.error || `Request failed (${response.status}).`);
    error.status = response.status;
    throw error;
  }

  if (data === null) {
    throw new Error('The server returned an unexpected response.');
  }

  return data;
}