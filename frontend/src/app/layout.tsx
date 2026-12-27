import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "StockVision",
  description: "مدیریت و نظارت هوشمند انبار",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="fa" dir="rtl" className="h-full antialiased">
      <body className="min-h-full bg-slate-50 text-slate-900">{children}</body>
    </html>
  );
}
