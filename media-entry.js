// 記事から直接開いたページ内のみ。識別情報は端末に保存しない。
(() => {
  const pages = {
    'pilates-karte-template': ['qiita','4e24072c57b5264d5399','6815231799'],
    'mogi-mensetsu-check-sheet': ['zenn','5cbeac56fa3009','6818479447']
  };
  const slug = location.pathname.split('/').pop().replace(/\.html$/, '');
  if (!Object.hasOwn(pages,slug)) return;
  const [source,article,id] = pages[slug];
  const q = new URLSearchParams(location.search);
  if (q.get('utm_source') !== source || q.get('utm_content') !== article) return;
  for (const a of document.querySelectorAll('a[href^="/go/"]')) {
    const link = new URL(a.href);
    if (link.origin !== location.origin || link.pathname !== '/go/'+id || link.searchParams.get('from') !== slug) continue;
    link.searchParams.set('media',source);
    a.href = link.href;
  }
  const send = () => {
    if (document.visibilityState !== 'visible') return;
    document.removeEventListener('visibilitychange',send);
    if (performance.getEntriesByType('navigation')[0]?.type === 'navigate')
      navigator.sendBeacon?.('/media-entry/'+article);
  };
  document.addEventListener('visibilitychange',send);
  send();
})();
