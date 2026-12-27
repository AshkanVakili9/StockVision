import { Suspense } from "react";
import { AutoRefresh } from "@/components/auto-refresh";
import { EventList } from "@/components/event-list";
import { StockTable } from "@/components/stock-table";
import { logout } from "@/lib/actions";
import { api } from "@/lib/api";
import { formatNumber } from "@/lib/format";
import type { DetectionEvent, Page, Product, StockLevel } from "@/lib/types";

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">داشبورد انبار</h1>
        <form action={logout}>
          <button className="rounded-lg px-3 py-1 text-slate-600 hover:bg-slate-200">خروج از حساب</button>
        </form>
      </header>
      <Suspense fallback={<p className="mt-8 text-slate-600">در حال بارگذاری…</p>}>
        <Dashboard />
      </Suspense>
    </div>
  );
}

async function Dashboard() {
  const [levels, pending, recent, products] = await Promise.all([
    api<StockLevel[]>("/stock-levels/"),
    api<Page<DetectionEvent>>("/events/?status=PENDING"),
    api<Page<DetectionEvent>>("/events/"),
    api<Page<Product>>("/products/"),
  ]);
  const total = levels.reduce((sum, level) => sum + level.quantity, 0);
  const mismatched = levels.filter((level) => level.discrepancy).length;

  return (
    <main className="mt-6 space-y-10">
      <AutoRefresh seconds={5} />
      <dl className="grid gap-4 sm:grid-cols-3">
        <Stat label="موجودی کل" value={total} />
        <Stat label="کالاهای دارای مغایرت" value={mismatched} />
        <Stat label="رویدادهای منتظر بررسی" value={pending.count} />
      </dl>
      <section>
        <h2 className="mb-3 text-lg font-semibold">موجودی</h2>
        <StockTable levels={levels} />
      </section>
      {pending.count > 0 && (
        <section>
          <h2 className="mb-3 text-lg font-semibold">منتظر بررسی</h2>
          <EventList events={pending.results} products={products.results} />
        </section>
      )}
      <section>
        <h2 className="mb-3 text-lg font-semibold">آخرین رویدادها</h2>
        <EventList
          events={recent.results.filter((event) => event.status !== "PENDING").slice(0, 10)}
          products={products.results}
        />
      </section>
    </main>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <dt className="text-sm text-slate-600">{label}</dt>
      <dd className="mt-1 text-3xl font-bold">{formatNumber(value)}</dd>
    </div>
  );
}
