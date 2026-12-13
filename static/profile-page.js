/* profile-page.js — Tabs, avatar preview, count-up animation, card stagger */

/* ── Tab Switching ── */
(function () {
    var tabs = document.querySelectorAll('.ph-tab');
    var panels = document.querySelectorAll('.ph-panel');
    var indicator = document.getElementById('phTabIndicator');

    function moveIndicator(tab) {
        var tabsEl = document.getElementById('phTabs');
        var tr = tab.getBoundingClientRect();
        var pr = tabsEl.getBoundingClientRect();
        indicator.style.width = tr.width + 'px';
        indicator.style.left = (tr.left - pr.left) + 'px';
    }

    tabs.forEach(function (tab) {
        tab.addEventListener('click', function () {
            tabs.forEach(function (t) { t.classList.remove('active'); });
            panels.forEach(function (p) { p.classList.remove('active'); });
            tab.classList.add('active');
            document.getElementById('tab-' + tab.dataset.tab).classList.add('active');
            moveIndicator(tab);
        });
    });

    // init indicator
    var activeTab = document.querySelector('.ph-tab.active');
    if (activeTab) moveIndicator(activeTab);

    window.addEventListener('resize', function () {
        var a = document.querySelector('.ph-tab.active');
        if (a) moveIndicator(a);
    });
})();

/* ── Avatar Preview ── */
function previewAvatar(input) {
    if (input.files && input.files[0]) {
        var reader = new FileReader();
        reader.onload = function (e) {
            var preview = document.getElementById('epAvatarPreview');
            preview.innerHTML = '<img src="' + e.target.result + '" style="width:100%;height:100%;object-fit:cover;">';
        };
        reader.readAsDataURL(input.files[0]);
    }
}

/* ── Count-Up + Card Stagger ── */
(function () {
    /* count-up */
    function countUp(el) {
        var target = parseInt(el.textContent, 10) || 0;
        if (target === 0) return;
        var dur = 800;
        var start = null;
        el.classList.add('counting');
        function step(ts) {
            if (!start) start = ts;
            var p = Math.min((ts - start) / dur, 1);
            var eased = 1 - Math.pow(1 - p, 3);
            el.textContent = Math.round(eased * target);
            if (p < 1) requestAnimationFrame(step);
            else { el.textContent = target; el.classList.remove('counting'); }
        }
        requestAnimationFrame(step);
    }

    document.querySelectorAll('.ph-stat-num').forEach(countUp);

    /* card stagger */
    function staggerPanel(panelId) {
        var panel = document.getElementById(panelId);
        if (!panel) return;
        var items = panel.querySelectorAll('.ph-team-card, .ph-player-row, .ph-game-card');
        items.forEach(function (el, i) {
            el.classList.remove('ph-stagger-item');
            void el.offsetWidth;
            el.style.animationDelay = (i * 0.06) + 's';
            el.classList.add('ph-stagger-item');
        });
    }

    var activeTab = document.querySelector('.ph-tab.active');
    if (activeTab) staggerPanel('tab-' + activeTab.dataset.tab);

    document.querySelectorAll('.ph-tab').forEach(function (tab) {
        tab.addEventListener('click', function () {
            setTimeout(function () { staggerPanel('tab-' + tab.dataset.tab); }, 20);
        });
    });
})();
