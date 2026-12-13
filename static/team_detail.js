/* team_detail.js — Carousel & game tab logic for team detail page */
var state = {};

function getCardW(gameId) {
    var track = document.getElementById('track-' + gameId);
    if (!track || !track.children.length) return 236;
    var card = track.children[0];
    var style = window.getComputedStyle(track);
    var gap = parseFloat(style.gap) || 16;
    return card.offsetWidth + gap;
}

function getVisible(gameId) {
    var container = document.querySelector('#game-players-' + gameId + ' .carousel-track-container');
    if (!container) return 1;
    var track = document.getElementById('track-' + gameId);
    var style = window.getComputedStyle(track);
    var gap = parseFloat(style.gap) || 16;
    var cardW = getCardW(gameId);
    // ปรับการคำนวณให้แม่นยำขึ้นโดยรวม Gap เข้าไปด้วย
    return Math.max(1, Math.floor((container.offsetWidth + gap) / cardW));
}

function initCarousel(gameId) {
    var track = document.getElementById('track-' + gameId);
    if (!track) return;
    state[gameId] = { index: 0, total: track.children.length };
    buildDots(gameId);
    updateCarousel(gameId);
}

function buildDots(gameId) {
    var visible = getVisible(gameId);
    var pages = Math.max(1, Math.ceil(state[gameId].total / visible));
    var container = document.getElementById('dots-' + gameId);
    if (!container) return;
    container.innerHTML = '';
    for (var i = 0; i < pages; i++) {
        var d = document.createElement('div');
        d.className = 'dot' + (i === 0 ? ' active' : '');
        d.onclick = (function (idx) {
            return function () {
                state[gameId].index = idx * getVisible(gameId);
                updateCarousel(gameId);
            };
        })(i);
        container.appendChild(d);
    }
}

function updateCarousel(gameId) {
    var visible = getVisible(gameId);
    var cardW = getCardW(gameId);
    var s = state[gameId];
    var track = document.getElementById('track-' + gameId);
    if (!track) return;
    track.style.transform = 'translateX(-' + (s.index * cardW) + 'px)';

    // เช็กปุ่มป้องกันการ Error ถ้าหา Element ไม่เจอ
    var prevBtn = document.getElementById('prev-' + gameId);
    var nextBtn = document.getElementById('next-' + gameId);
    if (prevBtn) prevBtn.disabled = s.index === 0;
    if (nextBtn) nextBtn.disabled = s.index + visible >= s.total;

    var page = Math.floor(s.index / visible);
    document.querySelectorAll('#dots-' + gameId + ' .dot').forEach(function (d, i) {
        d.classList.toggle('active', i === page);
    });
}

function slideCarousel(gameId, dir) {
    var visible = getVisible(gameId);
    var s = state[gameId];
    s.index = Math.max(0, Math.min(s.index + dir * visible, s.total - visible));
    updateCarousel(gameId);
}

function switchGameTab(gameId, el) {

    document.querySelectorAll('.game-players-section').forEach(function (s) {
        s.classList.remove('active');
    });
    document.querySelectorAll('.game-tab').forEach(function (t) {
        t.classList.remove('active');
    });

    var target = document.getElementById('game-players-' + gameId);
    if (target) {
        target.classList.add('active');
        el.classList.add('active');

        setTimeout(function () {
            // บังคับให้ build ใหม่ทุกครั้งที่เปลี่ยนแท็บเพื่อป้องกัน Error
            initCarousel(gameId);
        }, 100);
    }
}

document.addEventListener('DOMContentLoaded', function () {
    var first = document.querySelector('.game-players-section.active');
    if (first) {
        // ลบ parseInt ออกเพื่อให้รองรับ ID ที่เป็นชื่อเกม (String)
        var gameId = first.id.replace('game-players-', '');
        initCarousel(gameId);
    }
});