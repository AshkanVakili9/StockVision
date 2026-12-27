"use client";

import { useActionState } from "react";
import { login } from "@/lib/actions";

const inputClass =
  "mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 focus:outline-2 focus:outline-teal-700";

export default function LoginPage() {
  const [error, action, pending] = useActionState(login, null);

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center px-4">
      <h1 className="text-2xl font-bold">StockVision</h1>
      <p className="mt-1 text-slate-600">برای دیدن وضعیت انبار وارد شوید.</p>
      <form action={action} className="mt-6 space-y-4">
        <label className="block">
          نام کاربری
          <input name="username" required autoComplete="username" dir="ltr" className={inputClass} />
        </label>
        <label className="block">
          رمز عبور
          <input
            name="password"
            type="password"
            required
            autoComplete="current-password"
            dir="ltr"
            className={inputClass}
          />
        </label>
        {error && (
          <p role="alert" className="text-red-700">
            {error}
          </p>
        )}
        <button
          disabled={pending}
          className="w-full rounded-lg bg-teal-700 py-2 font-medium text-white hover:bg-teal-800 disabled:opacity-60"
        >
          {pending ? "در حال ورود…" : "ورود"}
        </button>
      </form>
    </main>
  );
}
