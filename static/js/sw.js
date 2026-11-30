/* 약속 서비스 워커 — 앱 설치와 "기기 꺼짐" 화면을 담당
 * - 항상 네트워크를 먼저 씁니다 (코드를 고치면 바로 반영되도록).
 * - 네트워크가 안 되면 저장해 둔 화면을, 그것도 없으면 offline.html을 보여 줍니다.
 * - /api 와 /events 는 실시간 데이터라 절대 저장하지 않습니다.
 * 파일을 크게 바꿨으면 CACHE 이름의 숫자를 올리세요.
 */
const CACHE = 'yaksok-v3';
const SHELL = [
  '/static/offline.html',
  '/static/css/style.css',
  '/static/js/live.js',
  '/static/sounds/chime.wav',
  '/static/sounds/alert.wav',
  '/static/icons/icon-192.png',
  '/static/icons/favicon.png',
  '/static/icons/logo-mark.png',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/') || url.pathname === '/events') return;

  e.respondWith(
    fetch(e.request)
      .then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copy));
        }
        return res;
      })
      .catch(async () => {
        if (e.request.mode === 'navigate') return caches.match('/static/offline.html');
        return (await caches.match(e.request)) || Response.error();
      }),
  );
});
