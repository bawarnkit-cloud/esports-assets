/* admin-modal-fix.js — Override openModal/closeModal for scroll fix */
(function () {
    var _origOpen = window.openModal;
    var _origClose = window.closeModal;

    window.openModal = function (id) {
        if (_origOpen) _origOpen(id);
        var el = document.getElementById(id);
        if (el) {
            el.classList.add('open');
            el.scrollTop = 0;
        }
        document.body.classList.add('modal-open');
    };

    window.closeModal = function (id) {
        if (_origClose) _origClose(id);
        var el = document.getElementById(id);
        if (el) el.classList.remove('open');
        var anyOpen = document.querySelectorAll('.modal-overlay.open, .admin-modal.show');
        if (anyOpen.length === 0) {
            document.body.classList.remove('modal-open');
        }
    };
})();
