document.addEventListener('DOMContentLoaded', function () {

    /* ===== MATCH HERO BANNER SLIDER ===== */
    (function () {
        var slides = document.querySelectorAll('.mhb-slide');
        var dotsC = document.getElementById('mhbDots');
        if (!slides.length) return;
        var total = slides.length, cur = 0, timer;
        var DUR = 12000;

        function buildDots() {
            dotsC.innerHTML = '';
            for (var i = 0; i < total; i++) {
                var d = document.createElement('div');
                d.className = 'd' + (i === 0 ? ' active' : '');
                (function (idx) { d.addEventListener('click', function () { go(idx); }); })(i);
                dotsC.appendChild(d);
            }
        }

        function go(n) {
            slides[cur].classList.remove('active');
            dotsC.querySelectorAll('.d')[cur].classList.remove('active');
            cur = (n + total) % total;
            slides[cur].classList.add('active');
            dotsC.querySelectorAll('.d')[cur].classList.add('active');
        }

        function next() {
            go(cur + 1);
            timer = setTimeout(next, DUR);
        }

        buildDots();
        if (total > 1) timer = setTimeout(next, DUR);
    })();

    /* ===== SEARCH ===== */
    function loadSD(id, defaultIcon) {
        return Array.from(document.querySelectorAll('#' + id + ' span')).map(function (el) {
            return {
                name: el.dataset.name || '',
                sub: el.dataset.sub || '',
                img: el.dataset.img || '',
                url: el.dataset.url || '',
                round: !!el.dataset.round,
                icon: el.dataset.icon || defaultIcon
            };
        });
    }

    var SD = {
        teams: loadSD('sd-teams', '/static/images/teams.png'),
        players: loadSD('sd-players', '/static/images/player.png'),
        games: loadSD('sd-games', '/static/images/game.png'),
        tournaments: loadSD('sd-tournaments', '/static/images/Tour.png')
    };

    var cats = [
        { key: "teams", label: "Teams" },
        { key: "players", label: "Players" },
        { key: "games", label: "Games" },
        { key: "tournaments", label: "Tournaments" }
    ];

    function thumb(item) {
        if (item.img) {
            return '<img src="' + item.img + '" class="s-thumb' + (item.round ? '' : ' sq') + '">';
        }
        var icon = item.icon || '/static/images/player.png';
        if (icon.indexOf('/') === 0) {
            return '<div class="s-ph' + (item.round ? '' : ' sq') + '"><img src="' + icon + '" style="width:20px;height:20px;object-fit:contain;"></div>';
        }
        return '<div class="s-ph' + (item.round ? '' : ' sq') + '">' + icon + '</div>';
    }

    function doSearch(q) {
        var dd = document.getElementById('searchDropdown');
        q = q.trim().toLowerCase();
        if (!q) { dd.style.display = 'none'; return; }

        var html = '', found = 0;

        cats.forEach(function (cat) {
            var hits = SD[cat.key].filter(function (x) {
                return x.name.toLowerCase().indexOf(q) !== -1;
            });
            if (!hits.length) return;
            found += hits.length;
            html += '<div class="s-label">' + cat.label + '</div>';
            hits.slice(0, 4).forEach(function (item) {
                html += '<a href="' + item.url + '" class="s-item">'
                    + thumb(item)
                    + '<div class="s-info"><strong>' + item.name + '</strong>'
                    + (item.sub ? '<small>' + item.sub + '</small>' : '')
                    + '</div></a>';
            });
        });

        if (!found) html = '<div class="s-empty">ไม่พบผลลัพธ์</div>';
        dd.innerHTML = html;
        dd.style.display = 'block';
    }

    var searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', function () { doSearch(this.value); });
        searchInput.addEventListener('focus', function () { doSearch(this.value); });
    }

    document.addEventListener('click', function (e) {
        if (!e.target.closest('.search-wrapper')) {
            var dd = document.getElementById('searchDropdown');
            if (dd) dd.style.display = 'none';
        }
    });

    /* ===== SCROLL REVEAL — moved to base.js ===== */

    /* ===== COUNT-UP ANIMATION ===== */
    (function () {
        var counters = document.querySelectorAll('.stat-num[data-count]');
        if (!counters.length) return;

        function animateCount(el) {
            var target = parseInt(el.getAttribute('data-count'), 10) || 0;
            var start = 0;
            var duration = 900;
            var startTime = null;

            function step(ts) {
                if (!startTime) startTime = ts;
                var progress = Math.min((ts - startTime) / duration, 1);
                var eased = 1 - Math.pow(1 - progress, 3); // ease-out-cubic
                el.textContent = Math.round(eased * target);
                if (progress < 1) requestAnimationFrame(step);
                else el.textContent = target;
            }
            requestAnimationFrame(step);
        }

        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    animateCount(entry.target);
                    io.unobserve(entry.target);
                }
            });
        }, { threshold: 0.3 });

        counters.forEach(function (el) { io.observe(el); });
    })();

}); // end DOMContentLoaded