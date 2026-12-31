#!/usr/bin/env node
/**
 * generate-routes.js
 *
 * GitHub Pages serves static files only — there's no server to run per-item
 * routes. This script pre-builds them at deploy time instead: for every
 * project, blog post, and research entry defined in the `data` object inside
 * index.html, it writes a real file at /<category>/<slug>/index.html.
 *
 * Each generated file is a full copy of index.html (same app, same visuals,
 * same JS) with three changes:
 *
 *  1. A <head> for that item: unique <title>, meta description, canonical
 *     URL, Open Graph / Twitter tags, a type-appropriate JSON-LD block and a
 *     BreadcrumbList, plus a tiny inline `window.__ROUTE__` hint so the
 *     page's own routing JS auto-opens the right modal on load.
 *  2. A real <article> in the page itself: the item's own heading, its
 *     description, what it was built with, links to the live thing, and links
 *     to the other items. Without this every route page was the same shell,
 *     so search engines saw 24 URLs with identical body text.
 *  3. The hero's screen-reader <h1> is dropped, because the article carries
 *     the page's single <h1> now.
 *
 * It also fills the site index (the <nav class="site-index"> block, between
 * the INDEX markers) on every page, including index.html itself, so every
 * page links to every other page instead of only being reachable from the
 * sitemap.
 *
 * Usage:  node scripts/generate-routes.js
 */

const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
// v3 has its own homepage at /index.html. Route pages are still built from the v2 app.
const INDEX_PATH = path.join(ROOT, "v2", "index.html");
const SITE_URL = "https://mithunsidhaarth.in";
const CATEGORIES = ["projects", "blogs", "research"];

// Where "Close" on a route page goes: the matching place on the v3 homepage.
const ROOMS = new Set(["cue", "ravel", "adyu", "provenant", "aeris", "neuraspace", "nirvah", "outreachos"]);
const backTo = (category, slug) => category !== "projects" ? "/#writings" : "/#" + (ROOMS.has(slug) ? slug : "projects");

const CATEGORY_LABEL = { projects: "Projects", blogs: "Writing", research: "Research" };
const CATEGORY_CRUMB = { projects: "projects", blogs: "writing", research: "research" };
const KICKER = { projects: "Project", blogs: "Blog post", research: "Research" };
/** One line per project, for link previews: the title carries the name, this is the sentence under it. */
const PROJECT_LINES = {
  provenant: "A firewall between AI agents and their tools: all 231 scripted attacks contained, none of 53 legitimate actions blocked.",
  cue: "A notch for Windows in Rust that eleven coding agents plug into. No telemetry.",
  adyu: "An email signature studio: 431 designs, installs into Gmail in one click.",
  tara: "An app drawer for Windows that sits behind your windows. Press Alt and Space, type a few letters, press Enter. Early pre-release.",
  ravel: "Close any tab without losing your place. A local-only Chrome extension, MIT.",
  aeris: "Compares two satellite passes and shows what changed on the ground.",
  neuraspace: "A particle-driven spatial interface, built in React.",
  nirvah: "Connects donors with NGOs and follows each donation the whole way.",
  outreachos: "A self-hosted outreach CRM: it writes the drafts, you decide what leaves.",
  "portfolio-console": "MithunOS v2, a portfolio you could type into."
};

const MORE_LABEL = {
  projects: "More projects",
  blogs: "More writing",
  research: "More research notes"
};

function slugify(str) {
  return (str || "")
    .toString()
    .toLowerCase()
    .trim()
    .replace(/['’]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

function setMetaTag(html, selectorRegex, attr, value) {
  // selectorRegex must match the *whole* tag, with one capture group
  // around the attribute value to replace.
  return html.replace(selectorRegex, (full, before, after) => `${before}${escapeAttr(value)}${after}`);
}

function escapeAttr(str) {
  return String(str).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function escapeHtml(str) {
  return escapeAttr(str);
}

/** First ~158 characters of the item's own description, cut on a word. */
function shortDesc(text, max = 158) {
  const s = String(text || "").replace(/\s+/g, " ").trim();
  if (s.length <= max) return s;
  const cut = s.slice(0, max);
  const at = cut.lastIndexOf(" ");
  return (at > 60 ? cut.slice(0, at) : cut).replace(/[\s,;:.\-–—]+$/, "") + "…";
}

function readIndexHtml() {
  // The v2 page itself is noindex with its own canonical; the route pages are not.
  return fs.readFileSync(INDEX_PATH, "utf8")
    .replace('content="noindex, follow"', 'content="index, follow"')
    .replace('href="https://mithunsidhaarth.in/v2/"', 'href="https://mithunsidhaarth.in/"');
}

function extractDataObject(html) {
  const match = html.match(/let data=(\{[\s\S]*?\n\};)/);
  if (!match) {
    throw new Error("Could not find `let data={...};` in index.html — has the structure changed?");
  }
  const literal = match[1].replace(/;\s*$/, "");
  // The object literal only contains strings/numbers/arrays/objects — safe to eval in isolation.
  // eslint-disable-next-line no-eval
  const data = eval("(" + literal + ")");
  return data;
}

/** category -> [{ item, slug }], with the same de-duplication the writer uses. */
function buildSlugs(data) {
  const byCategory = {};
  for (const category of CATEGORIES) {
    const seen = new Set();
    const rows = [];
    (data[category] || []).forEach((item, index) => {
      let slug = slugify(item.title);
      if (!slug) {
        console.warn(`  ! Skipping ${category}[${index}] — title produced an empty slug.`);
        return;
      }
      if (seen.has(slug)) {
        console.warn(`  ! Duplicate slug "${slug}" in ${category} — appending index to disambiguate.`);
        slug = `${slug}-${index + 1}`;
      }
      seen.add(slug);
      rows.push({ item, slug });
    });
    byCategory[category] = rows;
  }
  return byCategory;
}

function routeUrl(category, slug) {
  return `${SITE_URL}/${category}/${slug}/`;
}

function breadcrumbLd(category, item, url) {
  const categoryLabel = CATEGORY_LABEL[category] || category;
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "Home", item: `${SITE_URL}/` },
      { "@type": "ListItem", position: 2, name: categoryLabel, item: `${SITE_URL}/#${CATEGORY_CRUMB[category]}` },
      { "@type": "ListItem", position: 3, name: item.title, item: url }
    ]
  };
}

function jsonLdFor(category, item, url) {
  if (category === "projects") {
    return {
      "@context": "https://schema.org",
      "@type": "CreativeWork",
      name: item.title,
      description: item.desc || "",
      url,
      author: { "@type": "Person", name: "Mithun Sidhaarth", url: SITE_URL },
      ...(Array.isArray(item.tags) && item.tags.length ? { keywords: item.tags.join(", ") } : {}),
      ...(item.demo && item.demo !== "#" ? { sameAs: [item.demo] } : {})
    };
  }
  if (category === "blogs") {
    return {
      "@context": "https://schema.org",
      "@type": "BlogPosting",
      headline: item.title,
      description: item.desc || "",
      url,
      mainEntityOfPage: url,
      author: { "@type": "Person", name: "Mithun Sidhaarth", url: SITE_URL }
    };
  }
  return {
    "@context": "https://schema.org",
    "@type": "ScholarlyArticle",
    headline: item.title,
    description: item.desc || "",
    url,
    author: { "@type": "Person", name: "Mithun Sidhaarth", url: SITE_URL }
  };
}

/** The visible, crawlable body of a route page. */
function articleHtml(category, item, rows) {
  const label = CATEGORY_LABEL[category] || category;
  const crumbHref = `/#${CATEGORY_CRUMB[category]}`;
  const parts = [];

  parts.push(`<article class="route-page">`);
  parts.push(
    `  <nav class="rp-crumb" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="${crumbHref}">${escapeHtml(label)}</a></nav>`
  );
  parts.push(`  <h1>${escapeHtml(item.title)}</h1>`);
  if (item.desc) parts.push(`  <p class="rp-lede">${escapeHtml(item.desc)}</p>`);

  if (category === "projects" && Array.isArray(item.tags) && item.tags.length) {
    parts.push(`  <p class="rp-meta"><b>Built with</b> ${item.tags.map(escapeHtml).join(" · ")}</p>`);
  }

  const links = [];
  if (item.demo && item.demo !== "#") {
    links.push(`<a href="${escapeAttr(item.demo)}" rel="noopener">Visit the live site ↗</a>`);
  }
  if (item.blog) {
    links.push(`<a href="${escapeAttr(item.blog)}" rel="noopener">Read the write-up ↗</a>`);
  }
  if (item.link && item.link !== item.blog) {
    const label2 = category === "blogs" ? "Read the full piece on Substack ↗" : "Read the full notes on Hashnode ↗";
    links.push(`<a href="${escapeAttr(item.link)}" rel="noopener">${label2}</a>`);
  }
  if (links.length) parts.push(`  <p class="rp-links">${links.join(" ")}</p>`);

  const others = rows.filter((r) => r.item.title !== item.title).slice(0, 8);
  if (others.length) {
    parts.push(`  <h2>${MORE_LABEL[category] || "More"}</h2>`);
    parts.push(`  <ul class="rp-more">`);
    for (const r of others) {
      parts.push(`    <li><a href="/${category}/${r.slug}/">${escapeHtml(r.item.title)}</a></li>`);
    }
    parts.push(`  </ul>`);
  }

  parts.push(
    `  <p class="rp-author">Mithun Sidhaarth is an AI/ML engineering student at BMS College of Engineering in Bengaluru who designs and ships AI-powered products end to end. <a href="/">More about him →</a></p>`
  );
  parts.push(`</article>`);
  return parts.join("\n");
}

/** The footer index that every page carries, filled from `data`. */
function indexNavHtml(data, slugs) {
  const cols = [];

  const projectLinks = (slugs.projects || [])
    .map((r) => `<li><a href="/projects/${r.slug}/">${escapeHtml(r.item.title)}</a></li>`)
    .join("");
  cols.push(
    `<div class="si-col">\n  <h2>Projects</h2>\n  <ul>${projectLinks}</ul>\n</div>`
  );

  const writingLinks = (slugs.blogs || [])
    .map((r) => `<li><a href="/blogs/${r.slug}/">${escapeHtml(r.item.title)}</a></li>`)
    .join("");
  const researchLinks = (slugs.research || [])
    .map((r) => `<li><a href="/research/${r.slug}/">${escapeHtml(r.item.title)}</a></li>`)
    .join("");
  cols.push(
    `<div class="si-col">\n  <h2>Writing</h2>\n  <ul>${writingLinks}${researchLinks}</ul>\n</div>`
  );

  cols.push(
    `<div class="si-col">\n  <h2>Elsewhere</h2>\n  <ul>` +
      `<li><a href="/">Home</a></li>` +
      `<li><a href="/resume.pdf">Resume</a></li>` +
      `<li><a href="https://github.com/MithunSidhaarth" rel="noopener">GitHub</a></li>` +
      `<li><a href="https://www.linkedin.com/in/mithunsidhaarth/" rel="noopener">LinkedIn</a></li>` +
      `<li><a href="https://mithunsidhaarth.substack.com" rel="noopener">Substack</a></li>` +
      `<li><a href="https://hashnode.com/@mithunsidhaarth" rel="noopener">Hashnode</a></li>` +
      `<li><a href="mailto:mithunsidhaartham@gmail.com">Email</a></li>` +
      `</ul>\n</div>`
  );

  return cols.join("\n");
}

/** Put the index inside the INDEX markers of a page. */
function fillIndex(html, navHtml) {
  if (!/<!-- INDEX:START -->[\s\S]*?<!-- INDEX:END -->/.test(html)) {
    throw new Error("Could not find the INDEX:START / INDEX:END markers in the page template.");
  }
  return html.replace(
    /<!-- INDEX:START -->[\s\S]*?<!-- INDEX:END -->/,
    `<!-- INDEX:START -->\n${navHtml}\n<!-- INDEX:END -->`
  );
}

function buildPage(template, category, item, slug, rows) {
  const url = routeUrl(category, slug);
  const title = `${item.title} — Mithun Sidhaarth`;
  const kicker = KICKER[category] || category;
  const description =
    (category === "projects" && PROJECT_LINES[slug]) ||
    shortDesc(item.desc) ||
    `${kicker}: ${item.title} — by Mithun Sidhaarth.`;

  let html = template;

  html = html.replace(/<title>[\s\S]*?<\/title>/, `<title>${escapeHtml(title)}</title>`);
  html = setMetaTag(html, /(<meta name="description" content=")[^"]*("\s*>)/, "content", description);
  html = setMetaTag(html, /(<link rel="canonical" href=")[^"]*("\s*>)/, "href", url);
  html = setMetaTag(html, /(<meta property="og:title" content=")[^"]*("\s*>)/, "content", title);
  html = setMetaTag(html, /(<meta property="og:description" content=")[^"]*("\s*>)/, "content", description);
  html = setMetaTag(html, /(<meta property="og:url" content=")[^"]*("\s*>)/, "content", url);
  html = setMetaTag(html, /(<meta name="twitter:title" content=")[^"]*("\s*>)/, "content", title);
  html = setMetaTag(html, /(<meta name="twitter:description" content=")[^"]*("\s*>)/, "content", description);
  if (category !== "projects") {
    html = setMetaTag(html, /(<meta property="og:type" content=")[^"]*("\s*>)/, "content", "article");
  }

  // Per-item share card (rendered into assets/og/<category>-<slug>.jpg), if one exists.
  const ogFile = `assets/og/${category}-${slug}.jpg`;
  if (fs.existsSync(path.join(ROOT, ogFile))) {
    html = setMetaTag(html, /(<meta property="og:image" content=")[^"]*("\s*>)/, "content", `${SITE_URL}/${ogFile}`);
    html = setMetaTag(html, /(<meta name="twitter:image" content=")[^"]*("\s*>)/, "content", `${SITE_URL}/${ogFile}`);
  }
  html = setMetaTag(html, /(<meta property="og:image:alt" content=")[^"]*("\s*>)/, "content", `${item.title} — ${kicker.toLowerCase()} by Mithun Sidhaarth`);

  // Swap the homepage's Person JSON-LD for item-specific blocks: the item's own
  // schema plus a BreadcrumbList (Person schema stays homepage-only — one Person
  // entity per site is enough).
  const itemLd = JSON.stringify(jsonLdFor(category, item, url), null, 2);
  const breadcrumbLdJson = JSON.stringify(breadcrumbLd(category, item, url), null, 2);
  html = html.replace(
    /<script type="application\/ld\+json">[\s\S]*?<\/script>/,
    `<script type="application/ld+json">\n${itemLd}\n</script>\n<script type="application/ld+json">\n${breadcrumbLdJson}\n</script>`
  );

  // The article carries this page's <h1>, so drop the hero's screen-reader one.
  // The article carries this page's <h1>, so the hero's screen-reader heading
  // becomes a plain div. The id stays: the hero letter animation reads #name.
  html = html.replace(
    /<h1 id="name" class="sr-only">Mithun Sidhaarth<\/h1>/,
    `<div id="name" class="sr-only">Mithun Sidhaarth</div>`
  );

  // The crawlable body, above the site index.
  html = html.replace(
    `<nav class="site-index" aria-label="All pages">`,
    `${articleHtml(category, item, rows)}\n<nav class="site-index" aria-label="All pages">`
  );

  // Tell the routing JS which item to auto-open. Inserted right before </head> —
  // a single, unambiguous anchor regardless of line-ending style (the source
  // file uses CRLF throughout, which broke a script-tag-text anchor here before).
  const routeHint = `<script>window.__ROUTE__ = {category:"${category}", slug:"${slug}"}; window.__BACK__ = "${backTo(category, slug)}";</script>\n`;
  if (!/<\/head>/.test(html)) {
    throw new Error("Could not find </head> in index.html to inject the route hint.");
  }
  html = html.replace(/<\/head>/, `${routeHint}</head>`);

  return { html, url };
}

function main() {
  let template = readIndexHtml();
  const data = extractDataObject(template);
  const slugs = buildSlugs(data);

  // Fill the site index in index.html itself, then use that as the template for
  // every route page so the index travels with them.
  const navHtml = indexNavHtml(data, slugs);
  template = fillIndex(template, navHtml);

  const today = new Date().toISOString().slice(0, 10);
  const routes = [
    { loc: `${SITE_URL}/`, priority: "1.0" },
    { loc: `${SITE_URL}/quick/`, priority: "0.9" }
  ];
  let written = 0;

  for (const category of CATEGORIES) {
    const rows = slugs[category] || [];
    for (const { item, slug } of rows) {
      const { html, url } = buildPage(template, category, item, slug, rows);
      const outDir = path.join(ROOT, category, slug);
      fs.mkdirSync(outDir, { recursive: true });
      fs.writeFileSync(path.join(outDir, "index.html"), html, "utf8");
      routes.push({ loc: url, priority: "0.8" });
      written += 1;
      console.log(`  + /${category}/${slug}/`);
    }
  }

  const sitemap =
    `<?xml version="1.0" encoding="UTF-8"?>\n` +
    `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    routes.map(r => `  <url>\n    <loc>${r.loc}</loc>\n    <lastmod>${today}</lastmod>\n    <priority>${r.priority}</priority>\n  </url>`).join("\n") +
    `\n</urlset>\n`;
  fs.writeFileSync(path.join(ROOT, "sitemap.xml"), sitemap, "utf8");

  console.log(`\nGenerated ${written} route page(s) and rewrote sitemap.xml with ${routes.length} URL(s).`);
}

main();
