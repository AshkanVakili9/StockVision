import { formatNumber, formatSigned } from "@/lib/format";
import type { StockLevel } from "@/lib/types";

export function StockTable({ levels }: { levels: StockLevel[] }) {
  if (levels.length === 0) {
    return <p className="text-slate-600">هنوز موجودی ثبت نشده. با اولین رویداد دوربین اینجا پر می‌شود.</p>;
  }
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
      <table className="w-full text-right">
        <thead className="bg-slate-100 text-sm text-slate-600">
          <tr>
            {["کالا", "انبار", "شمارش دوربین", "موجودی دفتری", "مغایرت"].map((title) => (
              <th key={title} className="px-4 py-3 font-medium whitespace-nowrap">
                {title}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {levels.map((level) => (
            <tr key={level.id}>
              <td className="px-4 py-3">
                {level.product_name}
                <span dir="ltr" className="mr-2 inline-block whitespace-nowrap text-sm text-slate-500">
                  {level.product_sku}
                </span>
              </td>
              <td className="px-4 py-3">{level.warehouse_name}</td>
              <td className="px-4 py-3 font-semibold">{formatNumber(level.quantity)}</td>
              <td className="px-4 py-3">
                {level.expected_quantity === null ? "ثبت نشده" : formatNumber(level.expected_quantity)}
              </td>
              <td className={`px-4 py-3 ${level.discrepancy ? "font-semibold text-red-700" : ""}`}>
                {level.discrepancy === null ? "نامشخص" : formatSigned(level.discrepancy)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
