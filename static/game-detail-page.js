/* game-detail-page.js — Premium interactions for the game detail hero + grid */

/* Teams & Players expand/collapse with smooth animation */
function toggleTeamCard(id) {
    var panel = document.getElementById('pp-' + id);
    var icon = document.getElementById('icon-' + id);
    if (!panel) return;
    
    if (panel.classList.contains('open')) {
        panel.style.maxHeight = panel.scrollHeight + 'px';
        requestAnimationFrame(function() {
            panel.style.maxHeight = '0px';
            panel.style.opacity = '0';
        });
        setTimeout(function() {
            panel.classList.remove('open');
            panel.style.maxHeight = '';
            panel.style.opacity = '';
        }, 300);
    } else {
        panel.classList.add('open');
        panel.style.maxHeight = '0px';
        panel.style.opacity = '0';
        requestAnimationFrame(function() {
            panel.style.maxHeight = panel.scrollHeight + 'px';
            panel.style.opacity = '1';
        });
        setTimeout(function() {
            panel.style.maxHeight = '';
            panel.style.opacity = '';
        }, 400);
    }
    
    if (icon) icon.classList.toggle('open');
}

/* ── Count-up animation for stat boxes ────────────────────────────────────── */
(function () {
    function animateStatBoxes() {
        var boxes = document.querySelectorAll('.stat-box .stat-value');
        if (!boxes.length) return;
        
        boxes.forEach(function(el, idx) {
            var text = el.textContent.trim();
            if (text === '—' || text === '') return;
            
            var prefix = '';
            var suffix = '';
            var num = text;
            
            // Extract $ prefix
            if (num.charAt(0) === '$') {
                prefix = '$';
                num = num.substring(1);
            }
            
            // Remove commas for parsing
            num = num.replace(/,/g, '');
            var target = parseFloat(num);
            if (!isFinite(target)) return;
            
            var duration = 1400;
            var startDelay = idx * 120; // Stagger each stat box
            var start = null;
            
            function ease(t) { 
                return t < 0.5 
                    ? 4 * t * t * t 
                    : 1 - Math.pow(-2 * t + 2, 3) / 2; 
            }
            
            function formatNum(n) {
                return Math.round(n).toLocaleString('en-US');
            }
            
            el.textContent = prefix + '0';
            
            setTimeout(function() {
                function frame(ts) {
                    if (!start) start = ts;
                    var p = Math.min(1, (ts - start) / duration);
                    var val = target * ease(p);
                    el.textContent = prefix + formatNum(val) + suffix;
                    if (p < 1) requestAnimationFrame(frame);
                    else el.textContent = prefix + formatNum(target) + suffix;
                }
                requestAnimationFrame(frame);
            }, startDelay);
        });
    }
    
    // Use IntersectionObserver to trigger when visible
    function initCountUp() {
        var statBoxes = document.querySelector('.stat-boxes');
        if (!statBoxes) return;
        
        if (!('IntersectionObserver' in window)) {
            animateStatBoxes();
            return;
        }
        
        var triggered = false;
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) {
                if (e.isIntersecting && !triggered) {
                    triggered = true;
                    animateStatBoxes();
                    io.disconnect();
                }
            });
        }, { threshold: 0.3 });
        io.observe(statBoxes);
    }
    
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCountUp);
    } else {
        initCountUp();
    }
})();

/* ── Stat box tilt effect on hover ──────────────────────────────────────── */
(function() {
    document.addEventListener('DOMContentLoaded', function() {
        var statBoxes = document.querySelectorAll('.stat-box');
        statBoxes.forEach(function(box) {
            box.addEventListener('mousemove', function(e) {
                var rect = box.getBoundingClientRect();
                var x = (e.clientX - rect.left) / rect.width - 0.5;
                var y = (e.clientY - rect.top) / rect.height - 0.5;
                box.style.transform = 'translateY(-4px) perspective(500px) rotateY(' + (x * 6) + 'deg) rotateX(' + (-y * 6) + 'deg)';
            });
            box.addEventListener('mouseleave', function() {
                box.style.transform = '';
            });
        });
    });
})();

/* ── Favorite button particle burst ──────────────────────────────────────── */
window.gdFavBurst = function (btn) {
    if (!btn) return;
    btn.classList.remove('bursting');
    void btn.offsetWidth; // restart animation
    btn.classList.add('bursting');

    var N = 12;
    for (var i = 0; i < N; i++) {
        var p = document.createElement('span');
        p.className = 'fav-particle';
        var angle = (i / N) * Math.PI * 2 + (Math.random() * 0.4 - 0.2);
        var dist = 28 + Math.random() * 22;
        p.style.setProperty('--fx', Math.cos(angle) * dist + 'px');
        p.style.setProperty('--fy', Math.sin(angle) * dist + 'px');
        p.style.animationDelay = (Math.random() * 40) + 'ms';
        btn.appendChild(p);
        (function (node) {
            setTimeout(function () { if (node.parentNode) node.parentNode.removeChild(node); }, 800);
        })(p);
    }

    setTimeout(function () { btn.classList.remove('bursting'); }, 600);
};

/* ── Smooth scroll-linked parallax for hero section ──────────────────────── */
(function() {
    var content = document.querySelector('.content');
    var hero = document.querySelector('.game-detail');
    if (!content || !hero) return;
    
    var ticking = false;
    content.addEventListener('scroll', function() {
        if (!ticking) {
            requestAnimationFrame(function() {
                var scrollY = content.scrollTop;
                if (scrollY < 500) {
                    var opacity = 1 - (scrollY / 400);
                    var translateY = scrollY * 0.15;
                    hero.style.opacity = Math.max(0, opacity);
                    hero.style.transform = 'translateY(' + translateY + 'px)';
                }
                ticking = false;
            });
            ticking = true;
        }
    });
})();
