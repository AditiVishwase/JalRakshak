const API_ROOT = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_ROOT}${path}`, options);
  } catch (error) {
    throw new Error("Cannot reach the JALRAKSHAK backend.");
  }
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Keep the HTTP status message when an error response is not JSON.
    }
    throw new Error(message);
  }
  return response;
}

export async function get(path) {
  return (await request(path)).json();
}

export function scenarioPath(path, scenario) {
  return `${path}?scenario=${encodeURIComponent(scenario)}`;
}

export { API_ROOT };
