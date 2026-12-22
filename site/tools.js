/* STEMEd+ Digital Tools: search and filter the listings in tools.json. */
(function () {
  'use strict';
  var PAGE = 40, state = { d: null, shown: PAGE };
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var K12 = ['Elementary', 'Middle school', 'High school'];
  function el(id) { return document.getElementById(id); }
  function node(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function ext(a) { a.target = '_blank'; a.rel = 'noopener noreferrer'; a.appendChild(node('span', 'vh', ' (opens in a new tab)')); return a; }
  function link(href, text, cls) { var a = node('a', cls, text); a.href = href; return ext(a); }
  function fill(sel, values, labels) { values.forEach(function (v, i) { var o = node('option', '', labels ? labels[i] : v); o.value = v; sel.appendChild(o); }); }
  function pretty(iso) { if (!iso) return ''; var p = iso.split('-'); return p.length < 3 ? iso : MONTHS[+p[1] - 1] + ' ' + (+p[2]) + ', ' + p[0]; }

  function matches(i) {
    var q = el('q').value.trim().toLowerCase(), dsc = el('discipline').value, lv = el('level').value, ty = el('type').value,
        kd = el('kind').value, mk = el('maker').value, ac = el('access').value, acc = el('accounts').value;
    if (q && [i.title, i.maker, i.partners, i.summary, i.types.join(' '), i.disciplines.join(' ')].join(' ').toLowerCase().indexOf(q) === -1) return false;
    // Tools for every STEM+ field show under every discipline except named-only ones (STEAM: Arts+STEM).
    var general = i.all_fields && (state.d.named_only || []).indexOf(dsc) === -1;
    if (dsc && !general && i.disciplines.indexOf(dsc) === -1) return false;
    if (lv === 'K-12' && !i.levels.some(function (x) { return K12.indexOf(x) !== -1; })) return false;
    if (lv && lv !== 'K-12' && i.levels.indexOf(lv) === -1) return false;
    if (ty && i.types.indexOf(ty) === -1) return false;
    if (kd && i.kind !== kd) return false;
    if (mk && i.maker_type !== mk) return false;
    if (ac && i.access !== ac) return false;
    if (acc && i.accounts !== acc) return false;
    return true;
  }

  function card(i) {
    var li = document.createElement('li');
    li.appendChild(link(i.url, i.title, 't'));
    li.appendChild(node('div', 'meta', i.maker + ' · ' + i.maker_type));
    if (i.summary) li.appendChild(node('p', 'sum', i.summary));
    var dl = node('dl', 'facts');
    function fact(term, val) { if (!val) return; var dd = node('dd'); if (typeof val === 'string') dd.textContent = val; else dd.appendChild(val); dl.appendChild(node('dt', '', term)); dl.appendChild(dd); }
    fact('Partners', i.partners);
    fact('Cost', i.extras ? 'Free. ' + i.extras + '.' : 'Free');
    if (i.ads && i.ads.length) fact('Ads', i.ads.join('; ') + ' (no tracking)');
    fact('License', i.access === 'Open' ? i.license : 'Free to use (not openly licensed)');
    fact('Accounts', i.accounts);
    if (i.awards.length) {
      var span = node('span');
      i.awards.forEach(function (a, n) {
        if (n) span.appendChild(document.createTextNode('; '));
        if (a.url) span.appendChild(link(a.url, a.agency + ' award ' + a.id));
        else span.appendChild(document.createTextNode(a.agency + ' award ' + a.id));
        if (a.title) span.appendChild(document.createTextNode(': ' + a.title + (a.awardee ? ' (' + a.awardee + ')' : '')));
      });
      fact('Federal funding', span);
    }
    if (i.languages.length) fact('Languages', i.languages.join(', '));
    fact('Last checked', pretty(i.checked));
    li.appendChild(dl);
    if (i.teaching_materials.length) {
      li.appendChild(node('div', 'meta', 'Free teaching materials:'));
      var ul = node('ul', 'tm');
      i.teaching_materials.forEach(function (m) { var x = node('li'); x.appendChild(link(m.url, m.name)); x.appendChild(document.createTextNode(' · ' + m.by)); ul.appendChild(x); });
      li.appendChild(ul);
    }
    if (i.phet.length) {
      var dsc = el('discipline').value, p = node('div', 'phet');
      p.appendChild(document.createTextNode('Browse simulations on PhET by field: '));
      i.phet.slice().sort(function (a, b) { return (b.label === dsc) - (a.label === dsc); })
        .forEach(function (x) { p.appendChild(link(x.url, x.label)); });
      li.appendChild(p);
    }
    var tags = node('div', 'tags');
    tags.appendChild(node('span', 'tag kind', i.kind));
    tags.appendChild(node('span', 'tag ' + (i.access === 'Open' ? 'open' : 'st'), i.access === 'Open' ? 'Openly licensed' : 'Free to use'));
    if (i.ads && i.ads.length) tags.appendChild(node('span', 'tag ads', 'Has ads'));
    if (i.all_fields) tags.appendChild(node('span', 'tag', 'All STEM+ fields'));
    else i.disciplines.forEach(function (x) { tags.appendChild(node('span', 'tag', x)); });
    i.types.concat(i.levels).forEach(function (x) { tags.appendChild(node('span', 'tag k', x)); });
    li.appendChild(tags);
    var acts = node('div', 'acts');
    acts.appendChild(link(i.url, 'Open the tool'));
    acts.appendChild(link(updateUrl(i), 'Report a correction'));
    li.appendChild(acts);
    return li;
  }

  function sorted(items) {
    if (el('sort').value === 'new') return items.slice().sort(function (a, b) { return a.first_seen < b.first_seen ? 1 : a.first_seen > b.first_seen ? -1 : a.title.localeCompare(b.title); });
    return items;   // already by name
  }
  function chips() {
    Array.prototype.forEach.call(document.querySelectorAll('.role'), function (b) {
      var set = JSON.parse(b.dataset.set);
      b.setAttribute('aria-pressed', Object.keys(set).every(function (k) { return el(k).value === set[k]; }) ? 'true' : 'false');
    });
  }
  function render() {
    chips();
    var items = sorted(state.d.items.filter(matches)), list = el('list');
    list.innerHTML = '';
    el('count').textContent = items.length + (items.length === 1 ? ' tool' : ' tools');
    if (!items.length) { list.appendChild(node('li', 'empty', 'Nothing matches. Try clearing a filter.')); el('more').hidden = true; return; }
    items.slice(0, state.shown).forEach(function (i) { list.appendChild(card(i)); });
    el('more').hidden = items.length <= state.shown;
  }

  var IDS = ['q', 'discipline', 'level', 'type', 'kind', 'maker', 'access', 'accounts', 'sort'];
  function defaultValue(e) {
    if (e.tagName !== 'SELECT') return '';
    for (var k = 0; k < e.options.length; k++) if (e.options[k].defaultSelected) return e.options[k].value;
    return e.options[0].value;
  }
  function viewHash() {
    return IDS.map(function (id) { var e = el(id); return e.value !== defaultValue(e) ? id + '=' + encodeURIComponent(e.value) : null; }).filter(Boolean).join('&');
  }
  function readHash() {
    location.hash.replace(/^#/, '').split('&').forEach(function (p) {
      var kv = p.split('='); if (IDS.indexOf(kv[0]) !== -1 && kv.length === 2) el(kv[0]).value = decodeURIComponent(kv[1]);
    });
  }
  function changed() { state.shown = PAGE; var h = viewHash(); history.replaceState(null, '', h ? '#' + h : location.pathname + location.search); render(); }

  function issueUrl(template, title) { return state.d.site.repo_url + '/issues/new?template=' + template + (title ? '&title=' + encodeURIComponent(title) : ''); }
  function updateUrl(i) { return issueUrl('update_tool.yml', 'Update: ' + i.title) + '&listing=' + encodeURIComponent(i.title + ' (' + i.file + ')'); }

  function init(d) {
    state.d = d;
    var site = d.site;
    el('tagline').textContent = site.tagline;
    fill(el('discipline'), d.disciplines);
    fill(el('level'), d.levels);
    fill(el('type'), d.types);
    fill(el('kind'), d.kinds);
    fill(el('maker'), d.maker_types);
    fill(el('access'), ['Free to use'], ['Free to use (not openly licensed)']);
    fill(el('accounts'), d.accounts);
    readHash();
    Array.prototype.forEach.call(document.querySelectorAll('.role'), function (b) {
      b.addEventListener('click', function () { var set = JSON.parse(b.dataset.set); Object.keys(set).forEach(function (k) { el(k).value = set[k]; }); changed(); });
    });
    el('suggest2').href = issueUrl('suggest_tool.yml'); ext(el('suggest2'));
    el('update').href = issueUrl('update_tool.yml'); ext(el('update'));
    el('repo').href = site.repo_url; ext(el('repo'));
    el('commons').href = site.library; ext(el('commons'));
    el('morehead').href = site.commons_home; ext(el('morehead'));
    site.related.forEach(function (r) { var li = document.createElement('li'); li.appendChild(link(r.url, r.name)); li.appendChild(document.createTextNode(': ' + r.about)); el('related').appendChild(li); });
    el('curcount').textContent = d.items.length;
    if (d.review.length) {
      el('reviewbox').hidden = false; el('reviewsum').textContent = 'For maintainers: ' + d.review.length + ' listing(s) to check';
      d.review.forEach(function (r) { el('reviewlist').appendChild(node('li', '', r.title + ' (' + r.file + '): ' + r.why.join('; '))); });
    }
    el('updated').textContent = 'Updated ' + pretty(d.generated.slice(0, 10)) + '.';
    IDS.forEach(function (id) { el(id).addEventListener('input', changed); });
    el('more').addEventListener('click', function () { state.shown += PAGE; render(); });
    el('share').addEventListener('click', function () { navigator.clipboard && navigator.clipboard.writeText(location.href); el('share').textContent = 'Link copied'; });
    render();
    if (location.hash === '#add' || location.hash === '#included') el(location.hash.slice(1)).scrollIntoView();
  }

  fetch('tools.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(init).catch(function () {
    el('list').appendChild(node('li', 'empty', 'The listings could not be loaded. Please try again later.'));
  });
})();
