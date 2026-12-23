/* ---------------------------------------------------------------------------
   /articles — HeyCatch-published articles, rendered on the server.

   Why a function and not generated files: HeyCatch publishes an article on its
   own scheduled date (09:00 UTC). A static build would only pick that up on the
   next deploy, so "automatic publishing" would still wait on a human. This
   function asks the HeyCatch API at request time, so an article is live the
   minute HeyCatch posts it, with no build and nothing to remember.

   Why server-rendered and not a fetch() in the page: these are SEO articles.
   Crawlers get real HTML here, and the API key never reaches the browser — it
   lives in the HEYCATCH_API_KEY environment variable on Netlify only.

   Routed by netlify.toml: /articles -> here, /articles/<slug> -> here.
   (/blog is TankMate's, and stays TankMate's.)
--------------------------------------------------------------------------- */

import shell from './_shell.json' with { type: 'json' };

const API = 'https://api.heycatch.ai/v1/articles';
const SITE = 'https://ainovations.net';

/* Netlify's CDN holds the rendered page so a burst of readers is one call to
   HeyCatch, not hundreds. stale-while-revalidate keeps the page instant while
   the refresh happens behind it. */
const CACHE = 'public, max-age=300, stale-while-revalidate=3600';

const SOCIALS = [
  'https://www.linkedin.com/company/ainovations-llc/',
  'https://x.com/ainovationsllc',
  'https://www.instagram.com/ainovationsllc/',
  'https://www.threads.com/@ainovationsllc',
  'https://www.tiktok.com/@ainovationsllc',
  'https://www.youtube.com/@ainovationsllc',
  'https://www.facebook.com/profile.php?id=61594151075573'
];

const esc = (s) => String(s ?? '')
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

/* The API has never been documented publicly, so read every field name it could
   plausibly use rather than guessing one and shipping a blank page. */
const pick = (o, ...keys) => {
  for (const k of keys) {
    const v = k.split('.').reduce((a, p) => (a == null ? a : a[p]), o);
    if (v !== undefined && v !== null && v !== '') return v;
  }
  return '';
};

const slugOf = (a) => String(pick(a, 'slug', 'handle', 'path', 'id') || '')
  .replace(/^\/+|\/+$/g, '').split('/').pop();

const bodyOf = (a) => {
  const html = pick(a, 'html', 'content_html', 'contentHtml', 'bodyHtml', 'body_html');
  if (html) return String(html);
  const raw = String(pick(a, 'content', 'body', 'markdown', 'md') || '');
  return raw.includes('<') ? raw : mdToHtml(raw);
};

const dateOf = (a) => {
  const d = pick(a, 'publishedAt', 'published_at', 'publishDate', 'publish_date',
                    'postedAt', 'posted_at', 'date', 'scheduledFor', 'createdAt');
  if (!d) return '';
  const t = new Date(d);
  return isNaN(t) ? '' : t.toISOString().slice(0, 10);
};

const longDate = (iso) => {
  if (!iso) return '';
  const [y, m, d] = iso.split('-').map(Number);
  const months = ['January','February','March','April','May','June','July',
                  'August','September','October','November','December'];
  return `${d} ${months[m - 1]} ${y}`;
};

/* A deliberately small Markdown reader: only the constructs HeyCatch's articles
   actually use. Anything richer arrives as HTML and skips this entirely. */
function mdToHtml(md) {
  const lines = String(md).replace(/\r\n/g, '\n').split('\n');
  const out = [];
  let para = [], list = null;
  const inline = (t) => esc(t)
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*])\*([^*]+)\*/g, '$1<em>$2</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>');
  const flushP = () => { if (para.length) { out.push(`<p>${inline(para.join(' '))}</p>`); para = []; } };
  const flushL = () => { if (list) { out.push(`</${list}>`); list = null; } };
  for (const raw of lines) {
    const line = raw.trimEnd();
    const h = /^(#{1,6})\s+(.*)$/.exec(line);
    const ul = /^[-*+]\s+(.*)$/.exec(line);
    const ol = /^\d+[.)]\s+(.*)$/.exec(line);
    if (!line.trim()) { flushP(); flushL(); continue; }
    if (h) { flushP(); flushL(); out.push(`<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`); continue; }
    if (ul || ol) {
      flushP();
      const want = ul ? 'ul' : 'ol';
      if (list !== want) { flushL(); out.push(`<${want}>`); list = want; }
      out.push(`<li>${inline((ul || ol)[1])}</li>`);
      continue;
    }
    flushL();
    para.push(line.trim());
  }
  flushP(); flushL();
  return out.join('\n');
}

/* The first three articles were hand-built as pages at the site root before this
   existed. Serving them again under /articles/ would put the same words on two URLs
   and split their ranking, so send readers (and crawlers) to the original. */
async function staticTwin(slug) {
  try {
    const r = await fetch(`${SITE}/${slug}`, { method: 'HEAD', redirect: 'manual' });
    return r.status === 200;
  } catch { return false; }
}

async function load(path) {
  const key = process.env.HEYCATCH_API_KEY;
  if (!key) throw new Error('HEYCATCH_API_KEY is not set on this site');
  const r = await fetch(`${API}${path}`, {
    headers: { authorization: `Bearer ${key}`, accept: 'application/json' }
  });
  if (!r.ok) throw new Error(`HeyCatch API ${r.status}`);
  return r.json();
}

/* A single article MUST come from the detail endpoint. The list endpoint returns
   metadata ONLY — id, slug, title, meta_description, dates, keywords — and no
   content_html or content_markdown at all. Rendering an article out of a list
   entry therefore produces a headline, a byline and no words, which is exactly
   what shipped and sat public until 1 Dec 2026. Never read an article body from
   a list response. The detail endpoint wraps the record as {"article": {...}}
   and answers 404 for a slug it does not have. */
async function loadOne(slug) {
  const key = process.env.HEYCATCH_API_KEY;
  if (!key) throw new Error('HEYCATCH_API_KEY is not set on this site');
  const r = await fetch(`${API}/${encodeURIComponent(slug)}`, {
    headers: { authorization: `Bearer ${key}`, accept: 'application/json' }
  });
  if (r.status === 404) return null;
  if (!r.ok) throw new Error(`HeyCatch API ${r.status}`);
  const d = await r.json();
  return d.article || d.data || d;
}

function page({ title, description, canonical, head = '', crumbs, body }) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-SSSRNSG9P2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-SSSRNSG9P2');
</script>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="description" content="${esc(description)}" />
<meta name="theme-color" content="#071c2f" />
<link rel="canonical" href="${esc(canonical)}" />
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png" />
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<meta property="og:site_name" content="AInovations" />
<meta property="og:title" content="${esc(title)}" />
<meta property="og:description" content="${esc(description)}" />
<meta property="og:url" content="${esc(canonical)}" />
<meta property="og:image" content="${SITE}/ainovationslogo.png" />
<meta name="twitter:card" content="summary" />
<meta name="twitter:title" content="${esc(title)}" />
<meta name="twitter:description" content="${esc(description)}" />
<meta name="robots" content="index,follow,max-image-preview:large" />
<title>${esc(title)}</title>
${shell.style}
${head}
${shell.analytics}
</head>
<body>
${shell.nav}  <p class="crumbs">${crumbs}</p>
  <main>
    <article class="prose">
${body}
    </article>
${shell.tail}`;
}

const authorNode = {
  '@type': 'Person',
  name: 'Jarrid Pearson',
  jobTitle: 'Owner, AInovations LLC',
  url: `${SITE}/author/jarrid-pearson`,
  image: `${SITE}/founder.jpg`,
  worksFor: {
    '@type': 'Organization',
    name: 'AInovations LLC',
    url: `${SITE}/`,
    sameAs: SOCIALS.filter((u) => !u.includes('youtube'))
  },
  sameAs: [`${SITE}/author/jarrid-pearson`]
};

// Named separately from the author so the markup says plainly that a person,
// not a pipeline, stands behind what is published. The same line appears on the
// page itself, because the disclosure is for readers first and Google second.
const editorNode = {
  '@type': 'Person',
  name: 'Jarrid Pearson',
  jobTitle: 'Owner, AInovations LLC',
  url: `${SITE}/author/jarrid-pearson`
};

/* A reader who finishes an article and is not ready to pick a plan can leave an
   email here. It posts to the rent-a-site-inquiry Netlify form declared on
   /rent-a-site, so it lands exactly where those leads already land. The slug
   goes along so the lead says which article it came from. */
const leadCapture = (slug) => `      <form class="lead-capture" name="rent-a-site-inquiry" method="POST" action="/rent-a-site-thanks" style="margin-top:28px;padding:22px;border:1px solid rgba(128,128,128,.35);border-radius:14px">
        <input type="hidden" name="form-name" value="rent-a-site-inquiry" />
        <input type="hidden" name="business_description" value="Article email capture: /articles/${esc(slug)}" />
        <p hidden><label>Don't fill this out: <input name="bot-field" /></label></p>
        <p style="margin:0 0 6px;font-weight:700">Want this handled for your business? Leave your email.</p>
        <p style="margin:0 0 14px">We reply with questions and a plan for your business, usually within one business day.</p>
        <p style="margin:0 0 12px"><label for="lc-email">Email *</label><br /><input id="lc-email" name="email" type="email" required autocomplete="email" style="width:100%;max-width:420px;box-sizing:border-box;padding:12px;font:inherit;color:#0b1b24;background:#fff;border:1px solid #8aa;border-radius:8px" /></p>
        <p style="margin:0 0 16px"><label for="lc-business">Business name</label><br /><input id="lc-business" name="business_name" type="text" autocomplete="organization" style="width:100%;max-width:420px;box-sizing:border-box;padding:12px;font:inherit;color:#0b1b24;background:#fff;border:1px solid #8aa;border-radius:8px" /></p>
        <button type="submit" onclick="if(window.gtag)gtag('event','article_lead_capture_submit',{})" style="padding:12px 22px;font:inherit;font-weight:700;color:#06231f;background:#5eead4;border:0;border-radius:999px;cursor:pointer">Send Me the Details</button>
      </form>`;

const DISCLOSURE = `      <p class="byline">Written with AI assistance. Every piece here is reviewed and approved before publication by <a href="/author/jarrid-pearson">Jarrid Pearson</a>, owner of AInovations LLC, who is accountable for what appears on this site. Spot something wrong? Email <a href="mailto:jp@ainovations.net">jp@ainovations.net</a>.</p>`;

const publisherNode = {
  '@type': 'Organization',
  name: 'AInovations LLC',
  logo: { '@type': 'ImageObject', url: `${SITE}/ainovationslogo.png` },
  sameAs: SOCIALS
};

function renderIndex(articles) {
  const items = articles.map((a) => {
    const slug = slugOf(a);
    const title = pick(a, 'title', 'headline', 'name') || slug;
    const desc = pick(a, 'description', 'metaDescription', 'meta_description', 'excerpt', 'summary');
    const iso = dateOf(a);
    return `      <h2><a href="/articles/${esc(slug)}">${esc(title)}</a></h2>
      ${iso ? `<p class="byline">Published <time datetime="${esc(iso)}">${esc(longDate(iso))}</time></p>` : ''}
      ${desc ? `<p>${esc(desc)}</p>` : ''}`;
  }).join('\n');

  const body = `      <h1>Articles</h1>
      <p class="byline">By <a href="/author/jarrid-pearson" rel="author">Jarrid Pearson</a>, owner of AInovations LLC</p>
${DISCLOSURE}
      <p>Plain answers to the questions small-business owners actually type into Google. No rankings promised, no jargon, no pitch until the end.</p>
${items || '      <p>New articles are on the way. In the meantime the <a href="/guides">guides</a> cover the same ground in more depth.</p>'}
      <p><a href="/guides">Browse all guides &rsaquo;</a></p>`;

  const ld = {
    '@context': 'https://schema.org',
    '@type': 'Blog',
    name: 'AInovations Articles',
    url: `${SITE}/articles`,
    publisher: publisherNode,
    blogPost: articles.map((a) => ({
      '@type': 'BlogPosting',
      headline: pick(a, 'title', 'headline', 'name'),
      url: `${SITE}/articles/${slugOf(a)}`,
      datePublished: dateOf(a),
      author: authorNode,
      editor: editorNode
    }))
  };

  return page({
    title: 'Articles — AInovations',
    description: 'Plain answers to the questions small-business owners actually ask, from the team that builds and runs their websites and apps.',
    canonical: `${SITE}/articles`,
    head: `<script type="application/ld+json">${JSON.stringify(ld)}</script>`,
    crumbs: '<a href="/">AInovations</a> &rsaquo; Articles',
    body
  });
}

function renderArticle(a) {
  const slug = slugOf(a);
  const title = pick(a, 'title', 'headline', 'name') || slug;
  const desc = pick(a, 'description', 'metaDescription', 'meta_description', 'excerpt', 'summary');
  const iso = dateOf(a);
  const url = `${SITE}/articles/${slug}`;

  const ld = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: title,
    description: desc,
    author: authorNode,
    editor: editorNode,
    publisher: publisherNode,
    mainEntityOfPage: url,
    datePublished: iso,
    dateModified: iso
  };

  const body = `      <h1>${esc(title)}</h1>
      <p class="byline">By <a href="/author/jarrid-pearson" rel="author">Jarrid Pearson</a>, owner of AInovations LLC${iso ? ` &middot; Published <time datetime="${esc(iso)}">${esc(longDate(iso))}</time>` : ''}</p>
${DISCLOSURE}
${bodyOf(a)}
      <div class="final-cta">
${/crm|bookkeeping/i.test(slug)
    ? '        <p>If keeping the books and the customer list yourself is the part you keep putting off, that is what our small-business CRM is for: we build it around how you work, and we run it. <a href="/small-business-crm">See the CRM</a> or <a href="/pricing#crm">compare the CRM tiers</a>.</p>'
    : '        <p>If answering this yourself is the part you keep putting off, that is what we do: we build the site, we run it, you never touch it. <a href="/rent-a-site">See Rent-a-Site</a> or email <a href="mailto:jp@ainovations.net">jp@ainovations.net</a>.</p>'}
      </div>
${leadCapture(slug)}`;

  return page({
    title,
    description: desc,
    canonical: url,
    head: `<meta property="og:type" content="article" />\n<script type="application/ld+json">${JSON.stringify(ld)}</script>`,
    crumbs: `<a href="/">AInovations</a> &rsaquo; <a href="/articles">Articles</a> &rsaquo; ${esc(title)}`,
    body
  });
}

const html = (b, status = 200, extra = {}) => ({
  statusCode: status,
  headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': CACHE, ...extra },
  body: b
});

export async function handler(event) {
  /* Depending on how Netlify matched the rewrite, the path arrives either as the
     reader saw it (/articles/x) or as the internal function route
     (/.netlify/functions/blog/x). Accept both, and fall back to the raw URL. */
  let path = event.path || '';
  if (!path && event.rawUrl) { try { path = new URL(event.rawUrl).pathname; } catch {} }
  path = path.replace(/\/+$/, '');
  /* Checked against the raw path, because /articles-sitemap.xml does not match
     the route regex below (it wants /articles or /articles/<something>) and so
     fell through to the index, which served the articles page as XML. Both the
     reader's path and the internal function path are covered. */
  const wantsSitemap = /\/articles-sitemap\.xml$/i.test(path)
    || /^\/\.netlify\/functions\/blog\/sitemap\.xml$/i.test(path);

  const m = /^(?:\/\.netlify\/functions\/blog|\/articles)(?:\/(.*))?$/i.exec(path);
  const slug = m && m[1] ? decodeURIComponent(m[1]).replace(/\/+$/, '') : '';

  try {
    /* A live sitemap for the articles. sitemap.xml at the site root is a static
       file, so a HeyCatch article published after the last deploy is in no
       sitemap and linked from no page — Search Console reports exactly that:
       "No referring sitemaps detected / Referring page: None detected", which
       is why these never got discovered. This one is generated per request, so
       every future article is discoverable the moment it publishes, with no
       deploy. The LIST endpoint is the right source here and only here: a
       sitemap needs URLs and dates, never bodies. Articles that redirect to an
       older hand-built page at the site root are left out — that page is already
       in sitemap.xml and a redirecting URL does not belong in a sitemap. */
    if (wantsSitemap) {
      const data = await load('?limit=200');
      const list = data.articles || data.data || [];
      const rows = [];
      for (const a of list) {
        const s = slugOf(a);
        if (!s || (await staticTwin(s))) continue;
        const d = dateOf(a);
        rows.push(`  <url>\n    <loc>${esc(`${SITE}/articles/${s}`)}</loc>${d ? `\n    <lastmod>${esc(String(d).slice(0, 10))}</lastmod>` : ''}\n    <changefreq>monthly</changefreq>\n  </url>`);
      }
      return {
        statusCode: 200,
        headers: { 'content-type': 'application/xml; charset=utf-8', 'cache-control': CACHE },
        body: `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${rows.join('\n')}\n</urlset>\n`
      };
    }

    if (!slug) {
      const data = await load('?limit=50');
      const list = (data.articles || data.data || []).slice();
      list.sort((x, y) => String(dateOf(y)).localeCompare(String(dateOf(x))));
      return html(renderIndex(list));
    }

    if (await staticTwin(slug)) {
      return { statusCode: 301, headers: { location: `/${slug}`, 'cache-control': CACHE }, body: '' };
    }

    const found = await loadOne(slug);
    if (!found) {
      return html(page({
        title: 'Not found — AInovations',
        description: 'That article is not here.',
        canonical: `${SITE}/articles`,
        crumbs: '<a href="/">AInovations</a> &rsaquo; <a href="/articles">Articles</a>',
        body: '      <h1>That article is not here</h1>\n      <p>It may have moved. <a href="/articles">All articles</a> &middot; <a href="/guides">All guides</a></p>'
      }), 404, { 'cache-control': 'public, max-age=60' });
    }
    /* The hard stop. If the record still has no body for any reason, refuse to
       render rather than publishing a headline over empty space. A thrown error
       lands in the 503 below, which is uncached and does not tell a crawler to
       drop a real URL the way a 404 would. */
    if (!bodyOf(found).trim()) throw new Error(`HeyCatch returned no body for ${slug}`);

    return html(renderArticle(found));
  } catch (err) {
    /* Never show a stack trace on a public page, and never cache a failure. */
    return html(page({
      title: 'Articles — AInovations',
      description: 'Articles are briefly unavailable.',
      canonical: `${SITE}/articles`,
      crumbs: '<a href="/">AInovations</a> &rsaquo; Articles',
      body: '      <h1>Back in a moment</h1>\n      <p>This page could not load its articles just now. The <a href="/guides">guides</a> are all here in the meantime.</p>'
    }), 503, { 'cache-control': 'no-store' });
  }
}
