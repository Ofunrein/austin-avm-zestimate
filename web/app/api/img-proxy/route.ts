import { NextRequest, NextResponse } from "next/server";

function fallbackImage() {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="400" viewBox="0 0 640 400">
  <defs>
    <linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="#161616"/>
      <stop offset="1" stop-color="#2b2924"/>
    </linearGradient>
  </defs>
  <rect width="640" height="400" fill="url(#g)"/>
  <rect x="120" y="118" width="400" height="190" rx="6" fill="none" stroke="#8b7355" stroke-width="4"/>
  <path d="M150 180 L320 92 L490 180" fill="none" stroke="#c69c5d" stroke-width="8" stroke-linejoin="round"/>
  <rect x="205" y="214" width="75" height="94" fill="#222" stroke="#8b7355" stroke-width="4"/>
  <rect x="335" y="214" width="96" height="62" fill="#222" stroke="#8b7355" stroke-width="4"/>
  <text x="320" y="348" text-anchor="middle" fill="#d7c19a" font-family="monospace" font-size="20" letter-spacing="3">PROPERTY MEDIA</text>
</svg>`;
  return new NextResponse(svg, {
    headers: {
      "Content-Type": "image/svg+xml",
      "Cache-Control": "public, max-age=3600",
    },
  });
}

export async function GET(req: NextRequest) {
  const url = req.nextUrl.searchParams.get("url");
  if (!url || !url.startsWith("http")) {
    return fallbackImage();
  }
  try {
    const res = await fetch(url, {
      headers: {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": "https://www.zillow.com/",
        "Accept": "image/webp,image/avif,image/*,*/*",
      },
    });
    if (!res.ok) return fallbackImage();
    const buf = await res.arrayBuffer();
    const ct = res.headers.get("content-type") ?? "image/jpeg";
    return new NextResponse(buf, {
      headers: {
        "Content-Type": ct,
        "Cache-Control": "public, max-age=86400",
      },
    });
  } catch {
    return fallbackImage();
  }
}
