/* admin.js — Main Admin Panel Logic */

/* ─── Upload Loading Overlay for forms with video ─── */
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('form[enctype="multipart/form-data"]').forEach(function (form) {
        form.addEventListener('submit', function () {
            var videoInput = form.querySelector('input[type="file"][name="video"]');
            var hasVideo = videoInput && videoInput.files && videoInput.files.length > 0;
            if (!hasVideo) return; // no video — submit instantly, no overlay

            var modalContent = form.closest('.modal-content');
            if (!modalContent) return;
            modalContent.style.position = 'relative';

            var overlay = document.createElement('div');
            overlay.className = 'upload-overlay';

            var sizeMB = (videoInput.files[0].size / 1048576).toFixed(1);
            overlay.innerHTML =
                '<div class="upload-spinner"></div>' +
                '<div class="upload-label">Uploading video…</div>' +
                '<div class="upload-sub">' + sizeMB + ' MB — please wait</div>';

            modalContent.appendChild(overlay);
        });
    });
});

/* ─── Sidebar Toggle (Mobile) ─── */
function openSidebar() {
    var sb = document.getElementById('adminSidebar');
    var ov = document.getElementById('sidebarOverlay');
    if (sb) sb.classList.add('open');
    if (ov) ov.classList.add('active');
}

function closeSidebar() {
    var sb = document.getElementById('adminSidebar');
    var ov = document.getElementById('sidebarOverlay');
    if (sb) sb.classList.remove('open');
    if (ov) ov.classList.remove('active');
}

/* ─── Dashboard Animations ─── */
document.addEventListener('DOMContentLoaded', function() {
    // Heatmap grid generation
    var grid = document.getElementById('heatmapGrid');
    if (grid) {
        var levels = ['l1','l2','l3','l4','l5'];
        var pattern = [1,2,1,3,2,4,2,3,5,4,3,1,3,5,4,2,1,3,4,5,3,2,1,2,3,4,2,1,5,3,2,4,3,1,2,5];
        for (var i = 0; i < 36; i++) {
            var cell = document.createElement('div');
            cell.className = 'heatmap-cell ' + levels[(pattern[i] || 1) - 1];
            grid.appendChild(cell);
        }
    }

    // Prize pool progress bar animation
    var fill = document.getElementById('prizeProgress');
    if (fill) {
        setTimeout(function() { fill.style.width = '72%'; }, 300);
    }
});
// Table Search Filter
function filterTable(inputElement, tableId) {
    var filter = inputElement.value.toLowerCase();
    var table = document.getElementById(tableId);
    if (!table) return;
    var tr = table.getElementsByTagName("tr");

    // Loop through all table rows, and hide those who don't match the search query
    // Start from 1 to skip the header row
    for (var i = 1; i < tr.length; i++) {
        var row = tr[i];
        if (row.classList.contains('no-records')) continue; // Skip empty row indicator
        
        var textContent = row.textContent || row.innerText;
        if (textContent.toLowerCase().indexOf(filter) > -1) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }
    }
}

// Table Sorting
function sortTable(tableId, n) {
    var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
    table = document.getElementById(tableId);
    switching = true;
    dir = "asc"; 
    
    while (switching) {
        switching = false;
        rows = table.rows;
        
        for (i = 1; i < (rows.length - 1); i++) {
            shouldSwitch = false;
            x = rows[i].getElementsByTagName("TD")[n];
            y = rows[i + 1].getElementsByTagName("TD")[n];
            
            if (!x || !y) continue;
            
            var xContent = x.innerHTML.toLowerCase();
            var yContent = y.innerHTML.toLowerCase();
            
            // Try parsing as number for numeric columns (like ID)
            var xNum = parseFloat(xContent);
            var yNum = parseFloat(yContent);
            
            if (!isNaN(xNum) && !isNaN(yNum)) {
                if (dir == "asc") {
                    if (xNum > yNum) { shouldSwitch = true; break; }
                } else if (dir == "desc") {
                    if (xNum < yNum) { shouldSwitch = true; break; }
                }
            } else {
                if (dir == "asc") {
                    if (xContent > yContent) { shouldSwitch = true; break; }
                } else if (dir == "desc") {
                    if (xContent < yContent) { shouldSwitch = true; break; }
                }
            }
        }
        if (shouldSwitch) {
            rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
            switching = true;
            switchcount++;
        } else {
            if (switchcount == 0 && dir == "asc") {
                dir = "desc";
                switching = true;
            }
        }
    }
}

// Global Modals
window.openModal = function(id) {
    var el = document.getElementById(id);
    if (el) {
        el.classList.add('show', 'open');
        el.style.display = 'block';
        el.scrollTop = 0;
    }
    document.body.classList.add('modal-open');
}

window.closeModal = function(id) {
    var el = document.getElementById(id);
    if (el) {
        el.classList.remove('show', 'open');
        el.style.display = 'none';
    }
    document.body.classList.remove('modal-open');
}

// Close modals when clicking outside
window.addEventListener('click', function(event) {
    if (event.target.classList.contains('admin-modal') || event.target.classList.contains('modal-overlay')) {
        event.target.classList.remove('show', 'open');
        event.target.style.display = "none";
        document.body.classList.remove('modal-open');
    }
});

// Form Pre-fillers for Edit Modals
function openEditGame(btn) {
    document.getElementById('editGameForm').action = "/admin/edit_game/" + btn.getAttribute('data-id');
    document.getElementById('eg_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('eg_genre').value = btn.getAttribute('data-genre') || '';
    document.getElementById('eg_desc').value = btn.getAttribute('data-desc') || '';
    document.getElementById('eg_video_url').value = btn.getAttribute('data-video-url') || '';
    openModal('editGameModal');
}

function openEditTeam(btn) {
    document.getElementById('editTeamForm').action = "/admin/edit_team/" + btn.getAttribute('data-id');
    document.getElementById('et_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('et_short').value = btn.getAttribute('data-short') || '';
    document.getElementById('et_year').value = btn.getAttribute('data-year') || '';
    document.getElementById('et_desc').value = btn.getAttribute('data-desc') || '';
    document.getElementById('et_achievements').value = btn.getAttribute('data-achievements') || '';
    document.getElementById('et_ig').value = btn.getAttribute('data-ig') || '';
    document.getElementById('et_yt').value = btn.getAttribute('data-yt') || '';
    document.getElementById('et_color').value = btn.getAttribute('data-color') || '#ffffff';
    document.getElementById('et_stat1').value = btn.getAttribute('data-stat1') || 0;
    document.getElementById('et_stat2').value = btn.getAttribute('data-stat2') || 0;
    document.getElementById('et_stat3').value = btn.getAttribute('data-stat3') || 0;
    document.getElementById('et_stat4').value = btn.getAttribute('data-stat4') || 0;
    document.getElementById('et_stat5').value = btn.getAttribute('data-stat5') || 0;
    document.getElementById('et_stat6').value = btn.getAttribute('data-stat6') || 0;
    
    // Checkboxes for tournaments
    var tIds = (btn.getAttribute('data-tourneys') || '').split(',');
    document.querySelectorAll('.et-tourney-cb').forEach(function(cb) {
        cb.checked = tIds.includes(cb.value);
    });
    
    openModal('editTeamModal');
}

function openEditPlayer(btn) {
    document.getElementById('editPlayerForm').action = "/admin/edit_player/" + btn.getAttribute('data-id');
    document.getElementById('ep_nick').value = btn.getAttribute('data-nick') || '';
    document.getElementById('ep_role').value = btn.getAttribute('data-role') || '';
    document.getElementById('ep_nationality').value = btn.getAttribute('data-nat') || 'TH';
    document.getElementById('ep_team').value = btn.getAttribute('data-team') || '';
    document.getElementById('ep_game').value = btn.getAttribute('data-game') || '';
    document.getElementById('ep_instagram').value = btn.getAttribute('data-ig') || '';
    document.getElementById('ep_youtube').value = btn.getAttribute('data-yt') || '';
    document.getElementById('ep_bio').value = btn.getAttribute('data-bio') || '';
    document.getElementById('ep_achievements').value = btn.getAttribute('data-achievements') || '';
    
    document.getElementById('ep_mouse').value = btn.getAttribute('data-mouse') || '';
    document.getElementById('ep_keyboard').value = btn.getAttribute('data-keyboard') || '';
    document.getElementById('ep_headset').value = btn.getAttribute('data-headset') || '';
    document.getElementById('ep_mousepad').value = btn.getAttribute('data-mousepad') || '';
    document.getElementById('ep_monitor').value = btn.getAttribute('data-monitor') || '';
    
    document.getElementById('ep_stat1').value = btn.getAttribute('data-stat1') || 0;
    document.getElementById('ep_stat2').value = btn.getAttribute('data-stat2') || 0;
    document.getElementById('ep_stat3').value = btn.getAttribute('data-stat3') || 0;
    document.getElementById('ep_stat4').value = btn.getAttribute('data-stat4') || 0;
    document.getElementById('ep_stat5').value = btn.getAttribute('data-stat5') || 0;
    document.getElementById('ep_stat6').value = btn.getAttribute('data-stat6') || 0;
    
    openModal('editPlayerModal');
}

function openEditTournament(btn) {
    document.getElementById('editTournamentForm').action = "/admin/edit_tournament/" + btn.getAttribute('data-id');
    document.getElementById('et_t_id').value = btn.getAttribute('data-id') || '';
    document.getElementById('et_t_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('et_t_game').value = btn.getAttribute('data-game') || '';
    document.getElementById('et_t_location').value = btn.getAttribute('data-location') || '';
    document.getElementById('et_t_date').value = btn.getAttribute('data-date') || '';
    openModal('editTournamentModal');
}

function openEditMatch(btn) {
    document.getElementById('editMatchForm').action = "/admin/edit_match/" + btn.getAttribute('data-id');
    document.getElementById('em_tournament').value = btn.getAttribute('data-tournament') || '';
    document.getElementById('em_team1').value = btn.getAttribute('data-team1') || '';
    document.getElementById('em_team2').value = btn.getAttribute('data-team2') || '';
    document.getElementById('em_date').value = btn.getAttribute('data-date') || '';
    document.getElementById('em_time').value = btn.getAttribute('data-time') || '';
    
    // Scores
    var s1 = document.getElementById('s1-' + btn.getAttribute('data-id'));
    var s2 = document.getElementById('s2-' + btn.getAttribute('data-id'));
    document.getElementById('em_score1').value = s1 ? s1.value : '';
    document.getElementById('em_score2').value = s2 ? s2.value : '';
    
    document.getElementById('em_highlight').value = btn.getAttribute('data-highlight') || '';
    document.getElementById('em_stream').value = btn.getAttribute('data-stream') || '';
    
    openModal('editMatchModal');
}

function openEditCharacter(btn) {
    document.getElementById('editCharacterForm').action = "/admin/edit_character/" + btn.getAttribute('data-id');
    document.getElementById('ec_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('ec_game').value = btn.getAttribute('data-game') || '';
    document.getElementById('ec_role').value = btn.getAttribute('data-role') || '';
    document.getElementById('ec_skill').value = btn.getAttribute('data-skill') || '';
    document.getElementById('ec_video_url').value = btn.getAttribute('data-video-url') || '';
    openModal('editCharacterModal');
}

function openManageSkills(btn) {
    var charId = btn.getAttribute('data-id');
    var charName = btn.getAttribute('data-name');
    
    document.getElementById('manageSkillsTitle').textContent = "Manage Skills - " + charName;
    document.getElementById('ms_character_id').value = charId;
    
    var tbody = document.getElementById('skillsTableBody');
    tbody.innerHTML = '';
    
    var allSkillsDataEl = document.getElementById('allSkillsData');
    if (allSkillsDataEl) {
        var allSkills = JSON.parse(allSkillsDataEl.textContent || '[]');
        var charSkills = allSkills.filter(function(s) { return s.character_id == charId; });
        
        if (charSkills.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:20px; color:rgba(255,255,255,0.4);">No skills added yet</td></tr>';
        } else {
            charSkills.forEach(function(sk) {
                var tr = document.createElement('tr');
                tr.id = 'skill-row-' + sk.skill_id;
                tr.innerHTML =
                    '<td>' +
                        (sk.image
                            ? '<img src="/img/skill/' + sk.skill_id + '" style="width:36px; height:36px; border-radius:8px; object-fit:cover;">'
                            : '<div style="width:36px; height:36px; border-radius:8px; background:rgba(29, 185, 84, 0.1); display:flex; align-items:center; justify-content:center; color:#1db954;">⚡</div>') +
                    '</td>' +
                    '<td colspan="3" style="padding:8px 10px;">' +
                        '<form method="POST" action="/admin/edit_character_skill/' + sk.skill_id + '" enctype="multipart/form-data" ' +
                            'style="display:grid; grid-template-columns:70px 1fr 1.5fr auto; gap:8px; align-items:center; margin:0;">' +
                            '<input name="skill_key" value="' + escapeHtml(sk.skill_key || '') + '" placeholder="Key" style="padding:6px 8px; font-size:13px;">' +
                            '<input name="name" value="' + escapeHtml(sk.name || '') + '" required placeholder="Name" style="padding:6px 8px; font-size:13px;">' +
                            '<input name="description" value="' + escapeHtml(sk.description || '') + '" placeholder="Description" style="padding:6px 8px; font-size:13px;">' +
                            '<input type="file" name="image" accept="image/*" title="Replace icon" style="font-size:11px; max-width:120px;">' +
                        '</form>' +
                    '</td>' +
                    '<td>' +
                        '<form method="POST" action="/admin/delete_character_skill/' + sk.skill_id + '" style="margin:0;" onsubmit="return confirm(\'Delete this skill?\')">' +
                            '<button type="submit" class="btn-delete" style="padding:4px 8px; font-size:12px;">Delete</button>' +
                        '</form>' +
                    '</td>';
                tbody.appendChild(tr);
            });
        }
    }
    
    openModal('manageSkillsModal');
    // Reset new skill rows on each open
    msSkillCount = 0;
    var msContainer = document.getElementById('msNewSkillsContainer');
    if (msContainer) msContainer.innerHTML = '';
    updateMsSubmitBtn();
}

// Edit skill row — swap display row for an inline edit form
function editSkillRow(skillId) {
    var allSkills = JSON.parse(document.getElementById('allSkillsData').textContent || '[]');
    var sk = allSkills.find(function(s) { return s.skill_id == skillId; });
    if (!sk) return;

    var tr = document.getElementById('skill-row-' + skillId);
    if (!tr) return;

    tr.innerHTML =
        '<td colspan="5">' +
            '<form method="POST" action="/admin/edit_character_skill/' + skillId + '" enctype="multipart/form-data" ' +
                'style="display:flex; flex-direction:column; gap:10px; padding:8px 0;">' +
                '<div style="display:grid; grid-template-columns:80px 1fr 1fr; gap:10px; align-items:end;">' +
                    '<div class="form-row" style="margin:0;"><label style="font-size:11px;">Key</label>' +
                        '<input name="skill_key" value="' + (sk.skill_key || '') + '" placeholder="Q, E..." style="padding:6px 8px; font-size:13px;">' +
                    '</div>' +
                    '<div class="form-row" style="margin:0;"><label style="font-size:11px;">Name *</label>' +
                        '<input name="name" value="' + escapeHtml(sk.name || '') + '" required style="padding:6px 8px; font-size:13px;">' +
                    '</div>' +
                    '<div class="form-row" style="margin:0;"><label style="font-size:11px;">New Icon</label>' +
                        '<input type="file" name="image" accept="image/*" style="font-size:12px;">' +
                    '</div>' +
                '</div>' +
                '<div class="form-row" style="margin:0;"><label style="font-size:11px;">Description</label>' +
                    '<textarea name="description" rows="2" style="resize:vertical; padding:6px 8px; font-size:13px;">' + escapeHtml(sk.description || '') + '</textarea>' +
                '</div>' +
                '<div style="display:flex; gap:8px;">' +
                    '<button type="submit" class="btn-add" style="padding:5px 14px; font-size:12px;">Save</button>' +
                    '<button type="button" class="btn-delete" style="padding:5px 14px; font-size:12px;" ' +
                        'onclick="reopenSkillsModal()">Cancel</button>' +
                '</div>' +
            '</form>' +
        '</td>';
}

function reopenSkillsModal() {
    var charId = document.getElementById('ms_character_id').value;
    var btn = document.querySelector('[data-id="' + charId + '"][onclick*="openManageSkills"]');
    if (btn) { openManageSkills(btn); } else { closeModal('manageSkillsModal'); }
}

// Batch-save all skill text fields in one request (images untouched)
window.saveAllSkills = function (btn) {
    var forms = document.querySelectorAll('#skillsTableBody form[action*="/admin/edit_character_skill/"]');
    if (!forms.length) {
        alert('ไม่พบ skill ให้บันทึก');
        return;
    }
    
    var trigger = btn;
    if (trigger) { trigger.disabled = true; trigger.textContent = 'Saving...'; }

    var promises = Array.prototype.map.call(forms, function (f) {
        return fetch(f.action, {
            method: 'POST',
            body: new FormData(f)
        });
    });

    Promise.all(promises).then(function (responses) {
        var allOk = responses.every(function(r) { return r.ok || r.redirected; });
        if (allOk) {
            window.location.href = '/admin?tab=characters';
        } else {
            throw new Error('Some skills failed to save.');
        }
    }).catch(function (err) {
        console.error('[saveAllSkills]', err);
        alert('บันทึกไม่สำเร็จ: ' + err.message);
        if (trigger) { trigger.disabled = false; trigger.textContent = 'Save All'; }
    });
};

function escapeHtml(str) {
    var d = document.createElement('div');
    d.textContent = str;
    return d.innerHTML.replace(/"/g, '&quot;');
}

// Add Character dynamic skill fields
var newCharSkillCount = 0;
function addNewCharSkillRow() {
    newCharSkillCount++;
    var i = newCharSkillCount;
    var container = document.getElementById('addCharSkillsContainer');
    
    var div = document.createElement('div');
    div.style.background = 'rgba(255,255,255,0.03)';
    div.style.padding = '16px';
    div.style.borderRadius = '8px';
    div.style.border = '1px solid rgba(255,255,255,0.05)';
    div.style.position = 'relative';
    div.style.display = 'flex';
    div.style.flexDirection = 'column';
    div.style.gap = '12px';
    
    div.innerHTML = `
        <span onclick="this.parentElement.remove()" style="position:absolute; top:8px; right:12px; cursor:pointer; color:#ff4444; font-size:20px; font-weight:bold;">&times;</span>
        <div style="font-weight:bold; color:var(--admin-primary); margin-bottom:-4px;">Skill ${i}</div>
        <div style="display:grid; grid-template-columns:80px 1fr; gap:12px;">
            <div class="form-row">
                <label>Key</label>
                <input name="skill_key_${i}" placeholder="Q, E...">
            </div>
            <div class="form-row">
                <label>Name</label>
                <input name="skill_name_${i}" placeholder="Skill Name">
            </div>
        </div>
        <div class="form-row">
            <label>Description</label>
            <textarea name="skill_desc_${i}" rows="2" style="resize:vertical;"></textarea>
        </div>
        <div class="form-row">
            <label>Icon</label>
            <input type="file" name="skill_image_${i}" accept="image/*">
        </div>
    `;
    container.appendChild(div);
}

// Manage Skills modal — dynamic multi-skill add rows
var msSkillCount = 0;
function addMsSkillRow() {
    msSkillCount++;
    var i = msSkillCount;
    var container = document.getElementById('msNewSkillsContainer');
    
    var div = document.createElement('div');
    div.className = 'ms-skill-slot';
    div.style.cssText = 'background:rgba(255,255,255,0.03); padding:16px; border-radius:8px; border:1px solid rgba(255,255,255,0.05); position:relative; display:flex; flex-direction:column; gap:12px;';
    
    div.innerHTML = `
        <span onclick="removeMsSkillRow(this)" style="position:absolute; top:8px; right:12px; cursor:pointer; color:#ff4444; font-size:20px; font-weight:bold; line-height:1;">&times;</span>
        <div style="font-weight:bold; color:var(--admin-primary); margin-bottom:-4px;">Skill ${i}</div>
        <div style="display:grid; grid-template-columns:80px 1fr; gap:12px;">
            <div class="form-row">
                <label>Key</label>
                <input name="skill_key_${i}" placeholder="Q, E...">
            </div>
            <div class="form-row">
                <label>Name *</label>
                <input name="skill_name_${i}" placeholder="Skill Name" required>
            </div>
        </div>
        <div class="form-row">
            <label>Description</label>
            <textarea name="skill_desc_${i}" rows="2" style="resize:vertical;"></textarea>
        </div>
        <div class="form-row">
            <label>Icon</label>
            <input type="file" name="skill_image_${i}" accept="image/*">
        </div>
    `;
    container.appendChild(div);
    updateMsSubmitBtn();
}

function removeMsSkillRow(el) {
    el.parentElement.remove();
    updateMsSubmitBtn();
}

function updateMsSubmitBtn() {
    var container = document.getElementById('msNewSkillsContainer');
    var btn = document.getElementById('msSubmitSkillsBtn');
    if (!container || !btn) return;
    var count = container.querySelectorAll('.ms-skill-slot').length;
    btn.style.display = count > 0 ? 'inline-flex' : 'none';
    btn.textContent = count === 1 ? 'Save New Skill' : 'Save All ' + count + ' New Skills';
}

// Live Score Saving (AJAX)
function saveScore(btn) {
    var matchId = btn.getAttribute('data-id');
    var s1 = document.getElementById('s1-' + matchId).value;
    var s2 = document.getElementById('s2-' + matchId).value;
    var badge = document.getElementById('badge-' + matchId);
    
    btn.textContent = "...";
    
    fetch('/admin/update_score/' + matchId, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'team1_score=' + s1 + '&team2_score=' + s2
    }).then(res => res.json()).then(data => {
        btn.textContent = "Save";
        if (data.success) {
            if (badge) {
                badge.classList.add('show');
                setTimeout(() => badge.classList.remove('show'), 2000);
            }
        } else {
            alert('Error updating score');
        }
    }).catch(err => {
        btn.textContent = "Save";
        alert('Network error');
    });
}