/* teams-page.js — Teams page search filter */
function filterTeams() {
    var q = document.getElementById('teamSearch').value.toLowerCase().trim();
    var isSearching = q.length > 0;
    
    var links = document.querySelectorAll('#teamContainer .tm-card-link');
    var visible = 0;

    links.forEach(function (link) {
        var name = link.getAttribute('data-name') || '';
        
        if (!isSearching) {
            link.style.display = '';
            visible++;
        } else {
            var show = name.includes(q);
            link.style.display = show ? '' : 'none';
            if (show) visible++;
        }
    });

    document.getElementById('tmEmpty').style.display = (visible === 0) ? 'flex' : 'none';
    document.getElementById('tmCountBadge').textContent = visible;
}
