/**
 * Campus Library Desk – script.js
 * Minimal JavaScript for sidebar toggle, date display, table/catalogue filters, and alert dismissal.
 */

document.addEventListener('DOMContentLoaded', function () {

  // ─── Sidebar Toggle (Mobile) ──────────────────────────────────────────
  const sidebar   = document.getElementById('sidebar');
  const toggleBtn = document.getElementById('sidebar-toggle');
  const overlay   = document.getElementById('sidebar-overlay');

  function openSidebar() {
    if (sidebar) sidebar.classList.add('open');
    if (overlay) overlay.classList.add('visible');
    document.body.style.overflow = 'hidden';
  }

  function closeSidebar() {
    if (sidebar) sidebar.classList.remove('open');
    if (overlay) overlay.classList.remove('visible');
    document.body.style.overflow = '';
  }

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      if (sidebar && sidebar.classList.contains('open')) {
        closeSidebar();
      } else {
        openSidebar();
      }
    });
  }

  if (overlay) {
    overlay.addEventListener('click', closeSidebar);
  }

  window.addEventListener('resize', function () {
    if (window.innerWidth > 768) {
      closeSidebar();
    }
  });

  // ─── Current Date in Topbar ───────────────────────────────────────────
  const dateEl = document.getElementById('current-date');
  if (dateEl) {
    const now = new Date();
    const opts = { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' };
    dateEl.textContent = now.toLocaleDateString('en-IN', opts);
  }

  // ─── Auto-dismiss Flash Messages after 5 seconds ─────────────────────
  const alerts = document.querySelectorAll('.alert-flash');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-6px)';
      setTimeout(function () { alert.remove(); }, 400);
    }, 5000);
  });

  // ─── Set max date on date inputs to today ─────────────────────────────
  const dateInputs = document.querySelectorAll('input[type="date"]');
  dateInputs.forEach(function (input) {
    if (!input.max) {
      const today = new Date();
      const yyyy = today.getFullYear();
      const mm   = String(today.getMonth() + 1).padStart(2, '0');
      const dd   = String(today.getDate()).padStart(2, '0');
      input.max = `${yyyy}-${mm}-${dd}`;
    }
  });

  // ─── Client-side History Table Filter Pills (Student Dashboard) ───────
  document.querySelectorAll('.filter-pills[data-table-filter]').forEach(function (group) {
    const tableId = group.getAttribute('data-table-filter');
    const table = document.getElementById(tableId);
    if (!table) return;

    const buttons = group.querySelectorAll('.filter-pill-btn');
    const rows = table.querySelectorAll('tbody tr[data-status]');

    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const filter = btn.getAttribute('data-filter');
        buttons.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');

        rows.forEach(function (row) {
          if (filter === 'all' || row.getAttribute('data-status') === filter) {
            row.style.display = '';
          } else {
            row.style.display = 'none';
          }
        });
      });
    });
  });

  // ─── Catalogue Availability Filter & Grid/Table View Switcher ─────────
  const availFilter = document.getElementById('catalogue-avail-filter');
  const gridView    = document.getElementById('catalogue-grid-view');
  const tableView   = document.getElementById('catalogue-table-view');
  const viewToggle  = document.getElementById('catalogue-view-toggle');

  if (availFilter) {
    const buttons = availFilter.querySelectorAll('.filter-pill-btn');
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const val = btn.getAttribute('data-avail');
        buttons.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');

        document.querySelectorAll('[data-available]').forEach(function (el) {
          if (val === 'all' || el.getAttribute('data-available') === val) {
            el.style.display = '';
          } else {
            el.style.display = 'none';
          }
        });
      });
    });
  }

  if (viewToggle && gridView && tableView) {
    const viewButtons = viewToggle.querySelectorAll('.filter-pill-btn');
    viewButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const mode = btn.getAttribute('data-view');
        viewButtons.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');

        if (mode === 'table') {
          gridView.classList.add('d-none');
          tableView.classList.remove('d-none');
        } else {
          tableView.classList.add('d-none');
          gridView.classList.remove('d-none');
        }
      });
    });
  }

});
