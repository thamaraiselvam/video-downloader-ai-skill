(function () {
  // install boxes: tabs + copy
  document.querySelectorAll('[data-install]').forEach(function (box) {
    box.querySelectorAll('[data-tab]').forEach(function (b) {
      b.addEventListener('click', function () {
        box.querySelectorAll('[data-tab]').forEach(function (x) { x.classList.toggle('on', x === b); });
        box.querySelectorAll('[data-pane]').forEach(function (p) { p.hidden = p.dataset.pane !== b.dataset.tab; });
      });
    });
    box.querySelectorAll('.copy').forEach(function (c) {
      c.addEventListener('click', function () {
        var text = c.parentElement.querySelector('code').innerText;
        var done = function () { c.textContent = 'Copied'; setTimeout(function () { c.textContent = 'Copy'; }, 1500); };
        if (navigator.clipboard) navigator.clipboard.writeText(text).then(done);
        else done();
      });
    });
  });

  // hero variants: ?hero=a|b|c
  var pick = (new URLSearchParams(location.search).get('hero') || 'a').toLowerCase();
  document.querySelectorAll('[data-hero]').forEach(function (p) { p.hidden = p.dataset.hero !== pick; });
})();
