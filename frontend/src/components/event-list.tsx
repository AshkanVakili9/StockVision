import { confirmEvent, rejectEvent } from "@/lib/actions";
import { formatNumber, formatTime } from "@/lib/format";
import type { DetectionEvent, Product } from "@/lib/types";

const TYPE = { INBOUND: "ورود", OUTBOUND: "خروج" };
const STATUS = { PENDING: "منتظر بررسی", APPLIED: "ثبت شد", REJECTED: "رد شد" };

export function EventList({ events, products }: { events: DetectionEvent[]; products: Product[] }) {
  if (events.length === 0) {
    return <p className="text-slate-600">رویدادی برای نمایش نیست.</p>;
  }
  return (
    <ul className="divide-y divide-slate-100 rounded-xl border border-slate-200 bg-white">
      {events.map((event) => (
        <li key={event.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3">
          <span className="font-semibold">
            {TYPE[event.event_type]} {formatNumber(event.quantity)} عدد
          </span>
          <span>{event.product_name ?? "کالای نامشخص"}</span>
          <span className="text-sm text-slate-600">
            {event.warehouse_name}، {event.camera_name}، {formatTime(event.occurred_at)}
          </span>
          {event.status === "PENDING" ? (
            <ReviewForm event={event} products={products} />
          ) : (
            <span className="ms-auto text-sm text-slate-600">{STATUS[event.status]}</span>
          )}
        </li>
      ))}
    </ul>
  );
}

function ReviewForm({ event, products }: { event: DetectionEvent; products: Product[] }) {
  const field = "rounded-lg border border-slate-300 px-2 py-1";
  return (
    <form action={confirmEvent.bind(null, event.id)} className="ms-auto flex flex-wrap gap-2">
      <select name="product" required defaultValue="" aria-label="کالا" className={field}>
        <option value="" disabled>
          انتخاب کالا
        </option>
        {products.map((product) => (
          <option key={product.id} value={product.id}>
            {product.name}
          </option>
        ))}
      </select>
      <input
        name="quantity"
        type="number"
        min={1}
        required
        defaultValue={event.quantity}
        aria-label="تعداد"
        className={`${field} w-20`}
      />
      <button className="rounded-lg bg-teal-700 px-3 py-1 text-white hover:bg-teal-800">تأیید</button>
      <button
        formAction={rejectEvent.bind(null, event.id)}
        formNoValidate
        className="rounded-lg border border-slate-300 px-3 py-1 hover:bg-slate-100"
      >
        رد
      </button>
    </form>
  );
}
