import { clearToken, readToken } from "./session";

export async function post(path, body) {
  const headers = { "Content-Type": "application/json" };
  const token = readToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const response = await fetch(path, {
    method: "POST",
    headers,
    body: JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({}));
  if (response.status === 401) {
    clearToken();
    throw new Error(data.detail || "Token is not valid.");
  }
  if (!response.ok) {
    throw new Error(data.detail || "Request failed.");
  }
  return data;
}
