import "server-only";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

export const TOKEN_COOKIE = "stockvision_token";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

export function backendFetch(path: string, init?: RequestInit) {
  return fetch(`${BACKEND_URL}/api${path}`, init);
}

/** Calls the Django API as the signed-in user. Sends them to /login if they are not. */
export async function api<T>(path: string, body?: unknown): Promise<T> {
  const token = (await cookies()).get(TOKEN_COOKIE)?.value;
  if (!token) redirect("/login");

  const response = await backendFetch(path, {
    method: body === undefined ? "GET" : "POST",
    headers: { Authorization: `Token ${token}`, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 401) redirect("/login");
  if (!response.ok) throw new Error(`API ${path} answered ${response.status}`);
  return response.json();
}
