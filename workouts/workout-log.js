(function () {
  var STORAGE_KEY = 'pepttaya_workout_log_v1';

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function loadStore() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function saveStore(store) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
    } catch (e) { /* private mode or quota */ }
  }

  function programKey() {
    return document.body.getAttribute('data-program') || 'workout';
  }

  function dayState(store, day) {
    var p = store[programKey()] || (store[programKey()] = {});
    if (!p[day]) p[day] = { now: {}, last: {} };
    if (!p[day].now) p[day].now = {};
    if (!p[day].last) p[day].last = {};
    return p[day];
  }

  function setCount(card) {
    return $$('.set-row', card).length;
  }

  function readExercise(card) {
    var sets = $$('.set-row', card).map(function (row) {
      var w = $('input[data-field="weight"]', row);
      var r = $('input[data-field="reps"]', row);
      var d = $('input[data-field="done"]', row);
      return {
        weight: w ? String(w.value || '').trim() : '',
        reps: r ? String(r.value || '').trim() : '',
        done: !!(d && d.checked)
      };
    });
    return { sets: sets };
  }

  function emptySets(n) {
    var sets = [];
    for (var i = 0; i < n; i++) sets.push({ weight: '', reps: '', done: false });
    return { sets: sets };
  }

  function hasAnyValue(ex) {
    return (ex.sets || []).some(function (s) {
      return (s.weight && String(s.weight).trim()) || (s.reps && String(s.reps).trim()) || s.done;
    });
  }

  function cardName(card) {
    return (card.getAttribute('data-name') || '').trim();
  }

  function cardId(card) {
    return (card.getAttribute('data-ex') || '').trim();
  }

  function getLog(bucket, card) {
    if (!bucket) return undefined;
    var name = cardName(card);
    var id = cardId(card);
    if (name && bucket[name]) return bucket[name];
    if (id && bucket[id]) return bucket[id];
    return undefined;
  }

  function putLog(bucket, card, data) {
    var name = cardName(card);
    var id = cardId(card);
    if (name) bucket[name] = data;
    else if (id) bucket[id] = data;
  }


  function formatLast(set) {
    if (!set) return '';
    var w = (set.weight || '').trim();
    var r = (set.reps || '').trim();
    if (!w && !r) return '';
    if (w && r) return 'Last time: ' + w + ' × ' + r;
    if (w) return 'Last time: ' + w;
    return 'Last time: ' + r + ' reps';
  }

  function applyExercise(card, current, last) {
    var rows = $$('.set-row', card);
    rows.forEach(function (row, i) {
      var cur = (current && current.sets && current.sets[i]) || {};
      var prev = (last && last.sets && last.sets[i]) || {};
      var w = $('input[data-field="weight"]', row);
      var r = $('input[data-field="reps"]', row);
      var d = $('input[data-field="done"]', row);
      if (w) w.value = cur.weight || '';
      if (r) r.value = cur.reps || '';
      if (d) d.checked = !!cur.done;
      var lastEl = $('.set-last', row);
      if (lastEl) lastEl.textContent = formatLast(prev);
    });
  }

  function fillDay(panel) {
    var store = loadStore();
    var day = panel.getAttribute('data-day');
    var state = dayState(store, day);
    $$('.ex-card', panel).forEach(function (card) {
      applyExercise(card, getLog(state.now, card), getLog(state.last, card));
    });
  }

  function saveDay(panel) {
    var store = loadStore();
    var day = panel.getAttribute('data-day');
    var state = dayState(store, day);
    $$('.ex-card', panel).forEach(function (card) {
      putLog(state.now, card, readExercise(card));
    });
    state.updatedAt = new Date().toISOString();
    saveStore(store);
  }

  function resetDay(panel) {
    var store = loadStore();
    var day = panel.getAttribute('data-day');
    var state = dayState(store, day);
    var snapshot = {};
    var any = false;
    $$('.ex-card', panel).forEach(function (card) {
      var data = readExercise(card);
      putLog(snapshot, card, data);
      if (hasAnyValue(data)) any = true;
      putLog(state.now, card, emptySets(setCount(card)));
    });
    if (any) {
      state.last = snapshot;
      state.lastAt = new Date().toISOString();
    }
    saveStore(store);
    fillDay(panel);
  }

  function csvEscape(value) {
    var s = value == null ? '' : String(value);
    if (/[",\n\r]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function exportLog() {
    var store = loadStore();
    var program = programKey();
    var title = document.body.getAttribute('data-program-title') || program;
    var prog = store[program] || {};
    var rows = [['Program', 'Day', 'Session', 'Exercise', 'Set', 'Weight', 'Reps', 'Done', 'Saved at']];
    var panels = $$('.day-panel');
    panels.forEach(function (panel) {
      var day = panel.getAttribute('data-day');
      var dayLabel = panel.getAttribute('data-day-label') || day;
      var state = prog[day] || { now: {}, last: {} };
      $$('.ex-card', panel).forEach(function (card) {
        var name = cardName(card) || cardId(card);
        function addSession(session, data, savedAt) {
          if (!data || !data.sets) return;
          data.sets.forEach(function (set, i) {
            if (!set) return;
            if (!hasAnyValue({ sets: [set] })) return;
            rows.push([
              title, dayLabel, session, name, String(i + 1),
              set.weight || '', set.reps || '', set.done ? 'yes' : '',
              savedAt || ''
            ]);
          });
        }
        addSession('Last time', getLog(state.last, card), state.lastAt || '');
        addSession('Current', getLog(state.now, card), state.updatedAt || '');
      });
    });

    if (rows.length === 1) {
      rows.push([title, '', '', '', '', '', '', '', '']);
    }

    var csv = rows.map(function (r) { return r.map(csvEscape).join(','); }).join('\r\n');
    var blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = program + '-log.csv';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      URL.revokeObjectURL(a.href);
      a.remove();
    }, 0);
  }

  function activateTab(btn, opts) {
    var tabs = $$('.day-tab');
    var panels = $$('.day-panel');
    var day = btn.getAttribute('aria-controls');
    tabs.forEach(function (t) {
      var on = t === btn;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
    panels.forEach(function (p) {
      var on = p.id === day;
      p.classList.toggle('is-active', on);
      p.hidden = !on;
    });
    if (!opts || !opts.skipHash) {
      if (history.replaceState) history.replaceState(null, '', '#' + day);
    }
  }

  function tabFromHash() {
    var id = (location.hash || '').replace(/^#/, '');
    if (!id) return null;
    return $('.day-tab[aria-controls="' + id + '"]');
  }


  function initFormLightbox() {
    var box = document.getElementById("form-lightbox");
    if (!box) return;
    var img = box.querySelector("img");
    var cap = box.querySelector(".form-lightbox-caption");
    var closeBtn = box.querySelector(".form-lightbox-close");
    document.querySelectorAll(".ex-form-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var src = btn.getAttribute("data-form");
        var thumb = btn.querySelector("img");
        img.src = src;
        img.alt = thumb ? thumb.alt : "";
        cap.textContent = btn.getAttribute("data-caption") || "";
        if (typeof box.showModal === "function") box.showModal();
        else box.setAttribute("open", "");
      });
    });
    function closeBox() {
      if (typeof box.close === "function") box.close();
      else box.removeAttribute("open");
    }
    if (closeBtn) closeBtn.addEventListener("click", closeBox);
    box.addEventListener("click", function (e) {
      if (e.target === box) closeBox();
    });
  }

  function initTabs() {
    var tabs = $$('.day-tab');
    if (!tabs.length) return;
    var start = tabFromHash() || tabs[0];
    activateTab(start, { skipHash: !location.hash });

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () { activateTab(tab); });
      tab.addEventListener('keydown', function (e) {
        var i = tabs.indexOf(tab);
        var next = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = tabs[(i + 1) % tabs.length];
        if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === 'Home') next = tabs[0];
        if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) {
          e.preventDefault();
          next.focus();
          activateTab(next);
        }
      });
    });

    window.addEventListener('hashchange', function () {
      var t = tabFromHash();
      if (t) activateTab(t, { skipHash: true });
    });
  }

  function initLog() {
    $$('.day-panel').forEach(fillDay);

    document.addEventListener('input', function (e) {
      if (e.target.closest && e.target.closest('.ex-log')) {
        var panel = e.target.closest('.day-panel');
        if (panel) saveDay(panel);
      }
    });
    document.addEventListener('change', function (e) {
      if (e.target.closest && e.target.closest('.ex-log')) {
        var panel = e.target.closest('.day-panel');
        if (panel) saveDay(panel);
      }
    });

    $$('[data-action="reset-day"]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var panel = btn.closest('.day-panel');
        if (!panel) return;
        var ok = window.confirm('Clear today’s log for this day? If you entered anything, it will become the new “last time” values on this phone.');
        if (ok) resetDay(panel);
      });
    });

    $$('[data-action="export-log"]').forEach(function (btn) {
      btn.addEventListener('click', exportLog);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { initTabs(); initLog(); initFormLightbox(); });
  } else {
    initTabs();
    initLog();
    initFormLightbox();
  }
})();
