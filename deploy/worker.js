// Static assets + HTTP Range for audio (Workers static assets ignore Range; iOS Safari needs 206 for seeking)
// + /option/N : the same page advertising card option N, so each option can be previewed in a draft tweet.
const MEDIA = /\.(mp3|zip)$/;
const CARD = /^\/option\/([1-5])\/?$/;
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const cm = CARD.exec(url.pathname);
    if (cm) {
      const page = await env.ASSETS.fetch(new Request(new URL('/', url).toString()));
      const img = `${url.origin}/og/v4/card-${cm[1]}.jpg`;
      return new HTMLRewriter()
        .on('head', { element(e) { e.prepend('<base href="/">', { html: true }); } })
        .on('meta[property="og:image"]', { element(e) { e.setAttribute('content', img); } })
        .on('meta[name="twitter:image"]', { element(e) { e.setAttribute('content', img); } })
        .transform(page);
    }
    if (MEDIA.test(url.pathname)) {
      const full = await env.ASSETS.fetch(new Request(url.toString(), { method: 'GET' }));
      if (!full.ok) return full;
      const buf = await full.arrayBuffer(); const size = buf.byteLength;
      const type = full.headers.get('Content-Type') || (url.pathname.endsWith('.zip') ? 'application/zip' : 'audio/mpeg');
      const base = { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Cache-Control': 'public, max-age=86400', 'ETag': full.headers.get('ETag') || '' };
      const range = request.headers.get('Range');
      const m = range && /^bytes=(\d*)-(\d*)$/.exec(range.trim());
      if (!m) return new Response(request.method === 'HEAD' ? null : buf, { status: 200, headers: { ...base, 'Content-Length': String(size) } });
      let start = m[1] ? parseInt(m[1], 10) : Math.max(0, size - parseInt(m[2], 10));
      let end = (m[1] && m[2]) ? Math.min(parseInt(m[2], 10), size - 1) : size - 1;
      if (isNaN(start) || start > end || start >= size) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } });
      return new Response(request.method === 'HEAD' ? null : buf.slice(start, end + 1), { status: 206, headers: { ...base, 'Content-Range': `bytes ${start}-${end}/${size}`, 'Content-Length': String(end - start + 1) } });
    }
    return env.ASSETS.fetch(request);
  }
};
