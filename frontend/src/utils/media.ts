/** Backend may return a relative /media/... URL; make it absolute so <img> works from the Vite origin. */
export function mediaUrl(url: string | null | undefined): string | null {
  if (!url) return null
  if (/^https?:\/\//i.test(url)) return url
  try {
    const origin = new URL(import.meta.env.VITE_API_URL as string).origin
    return `${origin}${url.startsWith('/') ? '' : '/'}${url}`
  } catch {
    return url
  }
}
