// The buttons above a list show one kind of its lines, or all of them.
(function () {
  'use strict';
  [].forEach.call(document.querySelectorAll('.pick'), function (bar) {
    var root = bar.parentNode, buttons = [].slice.call(bar.querySelectorAll('button')); bar.hidden = false;
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'), k; if (!b) return; k = b.getAttribute('data-k');
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      [].forEach.call(root.querySelectorAll('[data-t]'), function (li) { li.hidden = !!k && li.getAttribute('data-t') !== k; });
      [].forEach.call(root.querySelectorAll('.grp'), function (g) { g.hidden = !g.querySelector('[data-t]:not([hidden])'); });
    });
  });
})();
