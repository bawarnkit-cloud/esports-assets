/* bg-crossfade.js — Shared background video crossfade (lazy-load) */
(function () {
    var vids = document.querySelectorAll('.bg-vid');
    if (!vids.length) return;

    function ensureLoaded(vid, cb) {
        /* ถ้ายังไม่มี src (ถูก defer ไว้ใน base.html) ให้ set แล้ว load */
        if (!vid.src) {
            var deferred = vid.getAttribute('data-src');
            if (deferred) {
                vid.src = deferred;
                vid.preload = 'auto';
                vid.load();
            }
        }
        if (vid.readyState >= 2) {
            cb();
        } else {
            vid.addEventListener('canplay', cb, { once: true });
        }
    }

    ensureLoaded(vids[0], function () {
        vids[0].play().catch(function () {});
    });

    function switchTo(i, nextIdx) {
        ensureLoaded(vids[nextIdx], function () {
            vids[nextIdx].currentTime = 0;
            vids[nextIdx].play().catch(function () {});
            vids[nextIdx].classList.add('active');
            vids[i].classList.remove('active');
            vids[i].pause();
        });
    }

    vids.forEach(function (vid, i) {
        vid.addEventListener('ended', function () {
            switchTo(i, (i + 1) % vids.length);
        });
        vid.addEventListener('error', function () {
            switchTo(i, (i + 1) % vids.length);
        });
    });
})();
