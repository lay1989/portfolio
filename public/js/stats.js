/* Cookie-free visit counter for layshahdev.com. Sends the page path, the
   referring site and, for clicks, the link's label and destination host to
   this site's own server. Nothing is stored in the browser. */
(function () {
  if (navigator.webdriver || location.pathname.indexOf('/admin') === 0) return;
  var endpoint = '/api/hit';
  function send(data) {
    var body = JSON.stringify(data);
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(endpoint, new Blob([body], { type: 'application/json' }))) return;
    } catch (e) { /* fall through */ }
    try { fetch(endpoint, { method: 'POST', body: body, headers: { 'Content-Type': 'application/json' }, keepalive: true, credentials: 'same-origin' }); } catch (e) { /* ignore */ }
  }
  var query = new URLSearchParams(location.search);
  send({ k: 'view', p: location.pathname, r: document.referrer, s: query.get('utm_source') || query.get('ref') || '' });

  function text(el) {
    var label = el.getAttribute('data-track') || el.getAttribute('aria-label') || el.textContent || '';
    return label.replace(/\s+/g, ' ').trim().slice(0, 80);
  }
  document.addEventListener('click', function (event) {
    var el = event.target.closest && event.target.closest('a[href], [data-track]');
    if (!el) return;
    var href = el.getAttribute('href') || '';
    var target = '';
    if (/^mailto:/i.test(href)) target = 'Email';
    else if (/^tel:/i.test(href)) target = 'Phone';
    else if (href) {
      try {
        var url = new URL(href, location.href);
        if (url.host !== location.host) target = url.hostname.replace(/^www\./, '');
        else if (el.hasAttribute('data-track') || /\.(pdf|zip)$/i.test(url.pathname)) target = url.pathname;
      } catch (e) { return; }
    }
    if (!target && !el.hasAttribute('data-track')) return;
    send({ k: 'click', p: location.pathname, l: text(el), t: target });
  }, { capture: true, passive: true });
})();
