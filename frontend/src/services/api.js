const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api/v1";

export async function checkBackendHealth() {
  const response = await fetch(
    `${API_BASE_URL}/health/`
  );

  if (!response.ok) {
    throw new Error("Unable to connect to Knowlix AI backend.");
  }

  return response.json();
}
