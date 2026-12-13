/* tournaments-page.js — Tournament list filter + stagger animation */

document.addEventListener('DOMContentLoaded', function () {
    // Apply staggered animation delay
    document.querySelectorAll('#trnGrid .trn-row').forEach(function (r) {
        var idx = parseFloat(r.getAttribute('data-idx') || 0);
        r.style.animationDelay = (idx * 0.04) + 's';
    });
});

function filterTrn() {
    var q = document.getElementById('trnSearch').value.toLowerCase().trim();
    var rows = document.querySelectorAll('#trnGrid .trn-row');
    var visible = 0;
    rows.forEach(function (r) {
        var match = !q || (r.getAttribute('data-name') || '').includes(q);
        r.style.display = match ? '' : 'none';
        if (match) visible++;
    });
    document.getElementById('trnEmpty').style.display = (visible === 0 && q) ? 'block' : 'none';
}
