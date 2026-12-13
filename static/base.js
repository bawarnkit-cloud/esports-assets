/* base.js — FAB Navigation + Flash auto-dismiss + Theme Toggle */


/* =============================================================================
   FAB Navigation
   ============================================================================= */

/* ── FAB Toggle ── */
function toggleFabMenu() {
    var fabContainer = document.getElementById('fabContainer');
    if (fabContainer) {
        var isActive = fabContainer.classList.toggle('active');
        localStorage.setItem('fabActive', isActive ? '1' : '0');
    }
}

/* restore FAB state on load */
document.addEventListener('DOMContentLoaded', function () {
    var fabContainer = document.getElementById('fabContainer');
    if (fabContainer && localStorage.getItem('fabActive') === '1') {
        fabContainer.classList.add('active');
    }
});

/* ── Flash Auto-Dismiss ── */
setTimeout(function () {
    document.querySelectorAll('.flash').forEach(function (el) {
        el.style.transition = 'opacity 0.4s';
        el.style.opacity = '0';
        setTimeout(function () { el.remove(); }, 400);
    });
}, 4000);

/* ── Scroll Reveal (Global) ── */
(function () {
    var els = document.querySelectorAll('[data-reveal]');
    if (!els.length) return;

    var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                io.unobserve(entry.target);
            }
        });
    }, { threshold: 0.08 });

    els.forEach(function (el) { io.observe(el); });
})();