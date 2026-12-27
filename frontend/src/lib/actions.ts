"use server";

import { refresh } from "next/cache";
import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { api, backendFetch, TOKEN_COOKIE } from "./api";

export async function login(_previousError: string | null, form: FormData) {
  let response: Response;
  try {
    response = await backendFetch("/auth/login/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: form.get("username"), password: form.get("password") }),
    });
  } catch {
    return "ارتباط با سرور برقرار نشد.";
  }
  if (response.status === 429) return "تلاش‌ها زیاد بود. یک دقیقه دیگر دوباره امتحان کنید.";
  if (response.status === 400) return "نام کاربری یا رمز عبور اشتباه است.";
  if (!response.ok) return "خطای سرور. دوباره امتحان کنید.";

  const { token } = await response.json();
  (await cookies()).set(TOKEN_COOKIE, token, {
    httpOnly: true,
    sameSite: "lax",
    secure: (await headers()).get("x-forwarded-proto") === "https",
    maxAge: 60 * 60 * 24 * 7,
  });
  redirect("/");
}

export async function logout() {
  (await cookies()).delete(TOKEN_COOKIE);
  redirect("/login");
}

export async function confirmEvent(eventId: number, form: FormData) {
  await api(`/events/${eventId}/confirm/`, {
    product: Number(form.get("product")),
    quantity: Number(form.get("quantity")),
  });
  refresh();
}

export async function rejectEvent(eventId: number) {
  await api(`/events/${eventId}/reject/`, {});
  refresh();
}
