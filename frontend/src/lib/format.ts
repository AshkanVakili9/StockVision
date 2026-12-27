const number = new Intl.NumberFormat("fa-IR");
const signed = new Intl.NumberFormat("fa-IR", { signDisplay: "exceptZero" });
const time = new Intl.DateTimeFormat("fa-IR", {
  dateStyle: "short",
  timeStyle: "short",
  timeZone: "Asia/Tehran",
});

export const formatNumber = (value: number) => number.format(value);
export const formatSigned = (value: number) => signed.format(value);
export const formatTime = (iso: string) => time.format(new Date(iso));
