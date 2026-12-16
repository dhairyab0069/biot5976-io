// Theme switch: light (the default), dark, or system (follows the OS). The prologue's inline
// script has already put the saved choice on <html data-theme> before first paint; this only
// wires the buttons. Storage can be blocked (private windows, previews), so every access is
// guarded and the page falls back to light.
(function () {
  var root = document.documentElement;
  var btns = document.querySelectorAll('[data-theme-set]');

  function mark(t) {
    Array.prototype.forEach.call(btns, function (b) {
      b.setAttribute('aria-checked', b.dataset.themeSet === t ? 'true' : 'false');
    });
  }

  Array.prototype.forEach.call(btns, function (b) {
    b.addEventListener('click', function () {
      var t = b.dataset.themeSet;
      root.setAttribute('data-theme', t);
      try { localStorage.setItem('aa-theme', t); } catch (e) {}
      mark(t);
    });
  });
  mark(root.getAttribute('data-theme') || 'light');
}());
