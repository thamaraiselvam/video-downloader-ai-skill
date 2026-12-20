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

  // hero wall of "sources -> verified files"
  var data = [
    ['HLS stream', 'cdn.example/video/master.m3u8', 'lesson-01.mp4', 92],
    ['Embedded player', 'player.example/embed/a1b2c3', 'webinar.mp4', 100],
    ['Playlist', 'site.example/playlist?id=42', '24 videos', 64],
    ['PDF viewer', 'viewer.html?file=%2Fhandout.pdf', 'handout.pdf', 100],
    ['Cloud doc', 'docs.example/document/d/xyz', 'notes (Doc).pdf', 100],
    ['DASH manifest', 'media.example/manifest.mpd', 'keynote.mp4', 78],
    ['Course page', 'learn.example/course/101', '42 lectures', 55],
    ['Signed URL', 'vod.example/hls?token=\u2026', 'demo.mp4', 100],
    ['Channel', 'site.example/@creator/videos', '118 videos', 33],
    ['Quiz page', 'learn.example/quiz/3', 'quiz (screenshots).pdf', 100],
    ['Direct file', 'files.example/slides.pdf', 'slides.pdf', 100],
    ['Login-gated', 'members.example/watch/77', 'session.mp4', 86]
  ];
  var wall = document.getElementById('wall');
  if (!wall) return;
  function tile(d) {
    var ok = d[3] === 100;
    return '<div class="tile"><div class="src mono"><span>' + d[0] + '</span><span class="chip mono">' + (ok ? 'verified' : 'downloading') + '</span></div>' +
      '<div class="url mono">' + d[1] + '</div><div class="bar"><b style="width:' + d[3] + '%"></b></div>' +
      '<div class="out mono"><span>' + d[2] + '</span><span class="' + (ok ? 'ok' : '') + '">' + (ok ? '\u2713' : d[3] + '%') + '</span></div></div>';
  }
  var cols = [[0, 3, 6, 9], [1, 4, 7, 10], [2, 5, 8, 11]];
  var speeds = ['70s', '84s', '98s'];
  wall.innerHTML = cols.map(function (idx, i) {
    var html = idx.map(function (k) { return tile(data[k]); }).join('');
    return '<div class="col' + (i === 1 ? ' down' : '') + '" style="--d:' + speeds[i] + '">' + html + html + '</div>';
  }).join('');
})();
