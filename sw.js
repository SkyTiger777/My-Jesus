/* ==========================================================================
   МОЛИТОВНИК :: службовий скрипт

   Дає дві речі: застосунок відкривається з піктограми на телефоні й працює
   без мережі. Друге тут важливіше за перше — молитовник потрібен у храмі,
   у дорозі та в лікарні, де зв'язку може не бути.

   Що кешуємо і як:
   • оболонка (сторінка, маніфест, піктограми, покажчик) — при встановленні;
   • тексти молитов (data/c-*.js) — щойно людина їх відкрила, назавжди:
     адреси мають мітку версії, тож старий вміст ніколи не підміниться;
   • шрифти Google — окремим сховищем, «показуємо старе, оновлюємо тихо»;
   • сама сторінка — спершу з мережі, і лише якщо мережі немає, з кеша,
     інакше людина місяцями бачила б стару версію.

   Мітку версії підставляє build.py. Нове складання = нове сховище, а старі
   прибираються при активації.
   ========================================================================== */
"use strict";

const VERSION = "37a0432a1f";
const SHELL   = "molytovnyk-shell-" + VERSION;
const TEXTS   = "molytovnyk-texts-" + VERSION;
const FONTS   = "molytovnyk-fonts";
const MINE    = [SHELL, TEXTS, FONTS];

const PRECACHE = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./data/index.js?v=37a0432a1f",
  "./assets/icon-192.png",
  "./assets/icon-512.png",
  "./assets/icon-maskable-512.png",
  "./assets/apple-touch-icon.png"
];

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(SHELL);
    /* Поштучно: якщо одного файлу немає, встановлення не має падати цілком. */
    await Promise.all(PRECACHE.map(u =>
      c.add(new Request(u, { cache: "reload" })).catch(() => {})));
    self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys
      .filter(k => k.startsWith("molytovnyk-") && MINE.indexOf(k) === -1)
      .map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

const isFont = u => u.hostname === "fonts.googleapis.com" || u.hostname === "fonts.gstatic.com";

async function cacheFirst(req, cacheName){
  /* Шукаємо в усіх сховищах, а не лише в тому, куди кластимемо: покажчик
     лежить в оболонці, а запити на data/ ідуть у сховище текстів. Інакше
     без мережі сторінка відкривалася б порожньою. */
  const hit = await caches.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res && res.ok) (await caches.open(cacheName)).put(req, res.clone());
    return res;
  } catch (e) {
    return new Response("", { status: 504, statusText: "Немає зв'язку" });
  }
}

async function staleWhileRevalidate(req, cacheName){
  const c = await caches.open(cacheName);
  const hit = await c.match(req);
  const net = fetch(req).then(res => {
    if (res && (res.ok || res.type === "opaque")) c.put(req, res.clone());
    return res;
  }).catch(() => null);
  return hit || net || Response.error();
}

/* Сторінка: спершу мережа, кеш — як запасний вихід. */
async function pageFirst(req){
  const c = await caches.open(SHELL);
  try {
    const res = await fetch(req);
    if (res && res.ok) c.put("./index.html", res.clone());
    return res;
  } catch {
    return (await c.match("./index.html")) || (await c.match("./")) || Response.error();
  }
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;

  let url;
  try { url = new URL(req.url); } catch { return; }

  if (req.mode === "navigate"){ e.respondWith(pageFirst(req)); return; }
  if (isFont(url)){ e.respondWith(staleWhileRevalidate(req, FONTS)); return; }
  if (url.origin !== self.location.origin) return;

  /* Тексти молитов і покажчик — адреси з міткою версії, отже незмінні. */
  if (/\/data\/[^/]+\.js$/.test(url.pathname)){ e.respondWith(cacheFirst(req, TEXTS)); return; }
  if (/\/assets\//.test(url.pathname)){ e.respondWith(cacheFirst(req, SHELL)); return; }
});

/* Сторінка питає, скільки молитов уже лежить у сховищі, і просить оновитися. */
self.addEventListener("message", e => {
  const msg = e.data || {};
  if (msg.type === "skipWaiting"){ self.skipWaiting(); return; }
  if (msg.type === "cacheState"){
    e.waitUntil((async () => {
      const c = await caches.open(TEXTS);
      const keys = await c.keys();
      const n = keys.filter(r => /\/data\/c-/.test(r.url)).length;
      (e.source || {}).postMessage && e.source.postMessage({ type: "cacheState", chunks: n });
    })());
  }
});
