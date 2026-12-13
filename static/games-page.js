/* games-page.js — Games page search filter */
function filterGames() {
    var q = document.getElementById('gameSearch').value.toLowerCase();
    var cards = document.querySelectorAll('.card-link');
    var empty = document.getElementById('gamesEmpty');
    var visible = 0;
    cards.forEach(function (c) {
        var name = c.getAttribute('data-name') || '';
        if (name.indexOf(q) !== -1) { c.classList.remove('hidden'); visible++; }
        else { c.classList.add('hidden'); }
    });
    empty.style.display = visible === 0 ? 'block' : 'none';
}
