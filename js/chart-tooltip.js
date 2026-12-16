// Chart hover: a SHARED tooltip. Hovering any mark lists every series at that
// x-position, not just the one the cursor happened to hit -- coincident points (two
// samplers both at 0.0) are otherwise indistinguishable, and the reader has no way to
// know a second series is hiding underneath the first.
//
// Scoped by data-panel as well as data-group, so a multi-panel chart never mixes
// "I_Acc at 4 frames" with "yes-rate at 4 frames" from the panel beside it.
(function () {
  var tip = document.getElementById('ctip');
  if (!tip) return;
  var SEL = '.cbar, .cdot';
  var lit = [];

  function clear() {
    lit.forEach(function (n) { n.classList.remove('hot'); });
    lit = [];
    tip.classList.remove('on');
  }

  function show(el, ev) {
    var svg = el.closest('svg');
    var g = el.dataset.group, pan = el.dataset.panel || '';
    var peers = [].slice.call(svg.querySelectorAll(SEL)).filter(function (n) {
      return n.dataset.group === g && (n.dataset.panel || '') === pan;
    });
    // Biggest first: with several rows the eye should land on the top value.
    peers.sort(function (a, b) {
      return (parseFloat(b.dataset.value) || 0) - (parseFloat(a.dataset.value) || 0);
    });

    lit.forEach(function (n) { n.classList.remove('hot'); });
    lit = peers;
    peers.forEach(function (n) { n.classList.add('hot'); });

    // The group is a frame count only on the sweep charts. Model names, samplers, words
    // and categories are all groups too, so the suffix is gated on the group being a
    // number -- otherwise the leaderboard reads "Eagle2.5-8B frames".
    var isN = /^\d+$/.test(g);
    var head = (pan ? pan + ' &middot; ' : '') + g
             + (isN && svg.querySelector('.cxl') ? (g === '1' ? ' frame' : ' frames') : '');
    var rows = peers.map(function (n) {
      var k = n.getAttribute('class').match(/k-[a-z0-9]+/);
      var swatch = k ? '<i class="cts ' + k[0] + '"></i>' : '';
      // Not every mark carries a number -- the word cloud names a benchmark and nothing else.
      var v = n.dataset.vlabel || n.dataset.value;
      return '<span class="ctr2">' + swatch + n.dataset.series
           + (v ? '<b>' + v + '</b>' : '') + '</span>';
    }).join('');
    tip.innerHTML = '<span class="cth">' + head + '</span>' + rows
                  + (peers[0].dataset.unit ? '<span class="ctu">'
                     + peers[0].dataset.unit + '</span>' : '');
    tip.classList.add('on');

    var r = tip.getBoundingClientRect();
    var x = Math.min(ev.clientX + 14, window.innerWidth - r.width - 8);
    var y = ev.clientY - r.height - 12;
    tip.style.left = Math.max(8, x) + 'px';
    tip.style.top = (y < 8 ? ev.clientY + 18 : y) + 'px';   // flip below near the top edge
  }

  document.addEventListener('mousemove', function (ev) {
    var el = ev.target.closest ? ev.target.closest(SEL) : null;
    if (el) { show(el, ev); } else if (lit.length) { clear(); }
  });
  document.addEventListener('scroll', clear, true);
})();
