// The snack machine: press a packet, its coil turns, it falls into the drawer, and the drawer says what you send and what the server runs. PUSH copies the request.
(function () {
  'use strict';
  var m = document.getElementById('machine'); if (!m) return;
  var cells = Array.prototype.slice.call(m.querySelectorAll('.c')), drawer = m.querySelector('.drawer'), tray = m.querySelector('.tray'), slip = m.querySelector('.slip'), flap = m.querySelector('.flap');
  var kinds = JSON.parse(m.dataset.kinds), codes = slip.querySelectorAll('code'), take = flap.querySelector('span'), words = take.textContent, copies = 0, back, now;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
  // the middle of the plate on each kind of packet, in the units of its drawing
  var plate = { bag: [50, 63], tin: [50, 66], can: [50, 67], box: [47.5, 75], bar: [50, 65], carton: [43.5, 78], pot: [50, 73] };
  function lying(c) {
    var s = c.querySelector('svg').cloneNode(true), at = plate[c.classList[1]], size = +c.classList[2].slice(1), lines = c.querySelector('dt button').innerText.trim().split(/\n/);
    Array.prototype.forEach.call(s.querySelectorAll('.turns,.wire'), function (g) { g.remove(); });
    var cut = s.querySelector('clipPath'), id = cut.id + '-' + (++copies); s.querySelector('[clip-path]').setAttribute('clip-path', 'url(#' + id + ')'); cut.id = id;
    lines.forEach(function (l, i) { var t = document.createElementNS('http://www.w3.org/2000/svg', 'text'); t.setAttribute('x', at[0]); t.setAttribute('y', at[1] + size * (0.33 + (i - (lines.length - 1) / 2) * 0.92)); t.style.fontSize = size + 'px'; t.textContent = l; s.querySelector('.p').appendChild(t); });
    return s;
  }
  function show(c) {
    var name = c.querySelector('dt').textContent;
    slip.querySelector('h3').textContent = name; slip.querySelector('.kind').textContent = kinds[c.dataset.t]; slip.querySelector('.kind').dataset.t = c.dataset.t;
    slip.querySelector('.what').textContent = c.querySelector('dd span').textContent.replace(/\.?$/, '.');
    codes[0].innerHTML = esc(c.dataset.ask).replace('"' + name + '"', '"<b>' + name + '</b>"');
    slip.querySelector('.verb').textContent = c.dataset.k === 'run' ? m.dataset.runs : m.dataset.gives;
    codes[1].textContent = c.querySelector('dd code, dd samp').textContent;
    tray.textContent = ''; tray.appendChild(lying(c)); take.textContent = words;
  }
  function call(c) {
    cells.forEach(function (x) { x.classList.toggle('on', x === c); }); now = c;
    if (calm || !c.animate) { show(c); return; }
    var p = c.querySelector('.p'), from = c.querySelector('svg').getBoundingClientRect(), s = lying(c), to = tray.getBoundingClientRect();
    if (!to.width) { to = drawer.getBoundingClientRect(); }
    // the coil turns: each turn moves up to the place of the one before it
    c.querySelector('.turns').animate([{ transform: 'translateY(0)' }, { transform: 'translateY(5px)' }], { duration: 170, iterations: 2 });
    s.setAttribute('class', 'drop'); s.style.width = from.width + 'px'; document.body.appendChild(s);
    var x = from.left, y = from.top, tx = to.left + to.width / 2 - from.width / 2, ty = to.top + to.height / 2 - from.height / 2, small = tray.clientWidth ? tray.clientWidth * 0.78 / from.width : 0.7;
    c.classList.add('gone');
    var fall = s.animate([
      { transform: 'translate(' + x + 'px,' + y + 'px)', easing: 'ease-out' },
      { transform: 'translate(' + x + 'px,' + (y - 6) + 'px) scale(1.07)', offset: 0.34, easing: 'cubic-bezier(.5,0,.9,.6)' },
      { transform: 'translate(' + tx + 'px,' + ty + 'px) rotate(-96deg) scale(' + small + ')', offset: 0.86, easing: 'ease-out' },
      { transform: 'translate(' + tx + 'px,' + ty + 'px) rotate(-82deg) scale(' + small + ')' }
    ], { duration: 340 + 560, fill: 'forwards' });
    fall.onfinish = function () {
      s.remove(); c.classList.remove('gone'); if (now === c) show(c);
      p.animate([{ transform: 'translateY(-9px) scale(.92)', opacity: 0, transformOrigin: '50px 60px' }, { transform: 'none', opacity: 1, transformOrigin: '50px 60px' }], { duration: 220, easing: 'ease-out' });
    };
  }
  cells.forEach(function (c) {
    var dt = c.querySelector('dt'), name = dt.textContent, b = document.createElement('button'), s = document.createElement('span'); b.type = 'button';
    s.innerHTML = { theharvester: 'the<wbr>harvester', searchsploit: 'search<wbr>sploit', linpeas: 'lin<wbr>peas' }[name] || name.replace(/_/g, '_<wbr>');
    s.innerHTML = s.innerHTML.replace(/<wbr>/g, '<br>'); b.appendChild(s); b.setAttribute('aria-label', name); dt.textContent = ''; dt.appendChild(b); b.addEventListener('click', function () { call(c); });
  });
  flap.addEventListener('click', function () {
    var t = 'curl http://localhost:7070 -d ' + "'" + codes[0].textContent + "'"; clearTimeout(back);
    function ok() { take.textContent = m.dataset.took; back = setTimeout(function () { take.textContent = words; }, 2600); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, function () { pick(); }); else pick();
    function pick() { var r = document.createRange(); r.selectNodeContents(codes[0]); var g = getSelection(); g.removeAllRanges(); g.addRange(r); }
  });
  drawer.hidden = false; cells[0].classList.add('on'); show(cells[0]);
})();
