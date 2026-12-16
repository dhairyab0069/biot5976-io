// The page's "bit of chaos": drifting dots behind the hero (orange = autism, blue = ADHD,
// purple where they collide), count-up numbers, and reveal-on-scroll. All decorative, all
// off under prefers-reduced-motion, and the page reads fully without any of it.
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var css = function (v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim() || '#888'; };

  // Reveal sections and charts as they come into view.
  var targets = document.querySelectorAll('section, .chart.euler, .chart.scat');
  Array.prototype.forEach.call(document.querySelectorAll('section'), function (s) { s.classList.add('reveal'); });
  if (reduce || !('IntersectionObserver' in window)) {
    Array.prototype.forEach.call(targets, function (t) { t.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.18 });
    Array.prototype.forEach.call(targets, function (t) { io.observe(t); });
  }

  // Count the headline numbers up from zero.
  Array.prototype.forEach.call(document.querySelectorAll('[data-to]'), function (el) {
    var to = parseFloat(el.dataset.to), dec = (el.dataset.to.split('.')[1] || '').length;
    var pre = el.dataset.pre || '', post = el.dataset.post || '';
    if (reduce) { el.textContent = pre + to.toFixed(dec) + post; return; }
    var run = function () {
      setTimeout(function () { el.textContent = pre + to.toFixed(dec) + post; }, 1500);		// always land on the real number, even if frames are throttled
      var t0 = performance.now();
      (function tick(now) {
        var k = Math.min(1, (now - t0) / 1300), v = to * (1 - Math.pow(1 - k, 3));
        el.textContent = pre + v.toFixed(dec) + post;
        if (k < 1) requestAnimationFrame(tick); else el.textContent = pre + to.toFixed(dec) + post;
      }(t0));
    };
    if ('IntersectionObserver' in window) {
      var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { run(); o.disconnect(); } });
      o.observe(el);
    } else { run(); }
  });

  // Hero canvas.
  var cv = document.getElementById('chaos');
  if (!cv || reduce) return;
  var ctx = cv.getContext('2d'), dots = [], W = 0, H = 0, mx = -999, my = -999, dpr = window.devicePixelRatio || 1;
  function size() {
    var r = cv.getBoundingClientRect(); W = r.width; H = r.height;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  size(); window.addEventListener('resize', size);
  function seed() {		// layout can still be zero-sized when the script first runs, so dots are created once the hero has a size
    var n = Math.round(Math.min(110, W / 9));
    for (var i = 0; i < n; i++) {
      dots.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .9, vy: (Math.random() - .5) * .9,
                  r: 3 + Math.random() * 5, kind: i % 3 === 0 ? 'asd' : 'adhd', hot: 0 });
    }
  }
  cv.parentNode.addEventListener('mousemove', function (e) { var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; });
  cv.parentNode.addEventListener('mouseleave', function () { mx = my = -999; });
  function frame() {
    if (!W) size();
    if (!dots.length && W) seed();
    var cA = css('--asd'), cB = css('--adhd'), cC = css('--both');
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < dots.length; i++) {
      var d = dots[i];
      d.vx += (Math.random() - .5) * .12; d.vy += (Math.random() - .5) * .12;		// a jittery, restless drift
      var dx = d.x - mx, dy = d.y - my, dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < 90) { d.vx += dx / dist * .6; d.vy += dy / dist * .6; }		// scatter from the cursor
      d.vx *= .97; d.vy *= .97; d.x += d.vx; d.y += d.vy;
      if (d.x < 0 || d.x > W) d.vx *= -1; if (d.y < 0 || d.y > H) d.vy *= -1;
      d.hot = Math.max(0, d.hot - .02);
    }
    for (i = 0; i < dots.length; i++) for (var j = i + 1; j < dots.length; j++) {		// orange meets blue: both turn purple for a moment
      var a = dots[i], b = dots[j];
      if (a.kind !== b.kind && Math.abs(a.x - b.x) < a.r + b.r && Math.abs(a.y - b.y) < a.r + b.r) { a.hot = b.hot = 1; }
    }
    dots.forEach(function (d) {
      ctx.beginPath(); ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
      ctx.fillStyle = d.hot > 0 ? cC : (d.kind === 'asd' ? cA : cB);
      ctx.globalAlpha = d.hot > 0 ? .9 : .5; ctx.fill();
    });
    ctx.globalAlpha = 1;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}());
