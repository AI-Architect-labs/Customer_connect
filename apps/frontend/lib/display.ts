export function money(value: string | number) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2, minimumFractionDigits: 0 }).format(Number(value));
}
export function mediaUrl(value?: string | null): string | undefined {
  if (!value) return;
  if (/^\/media\/[A-Za-z0-9_./-]+$/.test(value) && !value.includes("..")) return value;
  // Uploaded photos are served on every address of this site, so load them from the one in use.
  const uploaded = value.match(/^https?:\/\/[^/]+(\/media\/products\/[0-9]+\/[0-9a-f]{32}\.(?:jpg|png|webp))$/);
  if (uploaded) return uploaded[1];
  try {
    const url = new URL(value);
    if (["http:", "https:"].includes(url.protocol) && !url.username && !url.password) {
      if (["localhost", "127.0.0.1"].includes(url.hostname) && url.pathname.startsWith("/media/")) return url.pathname;
      return url.href;
    }
  } catch { return; }
}
export function externalUrl(value?: string | null) {
  const url = mediaUrl(value);
  return url && /^https?:\/\//.test(url) ? url : undefined;
}
/** Local date and time, or a calendar date that must not shift between time zones. */
export function when(value: string, dateOnly = false) {
  return new Intl.DateTimeFormat("en-IN", dateOnly ? { dateStyle: "medium", timeZone: "UTC" } : { dateStyle: "medium", timeStyle: "short" }).format(new Date(value));
}
export function whatsappUrl(value?: string | null) {
  return value && /^https:\/\/wa\.me\/[0-9]+\?/.test(value) ? value : null;
}
