/* TradeSense terminal core: realtime SSE quotes, screener filters, order ticket, and equity curve. */
(function () {
  'use strict';

  var CTX = (window.TS_CTX || '');
  var quotes = {};
  var prevQuotes = {};
  var pollTimer = null;
  var equityChart = null;

  function url(p) { return CTX + p; }

  /* ---------------- realtime SSE + polling fallback ---------------- */

  function connectRealtime() {
    if (window.EventSource) {
      var es = new EventSource(url('/stream/market'));
      var armed = false;
      es.addEventListener('snapshot', function (e) {
        armed = true;
        try {
          var d = JSON.parse(e.data);
          applyQuotes(d.quotes);
          updateHeaderMeta(d);
        } catch (err) {}
      });
      es.addEventListener('tick', function (e) {
        armed = true;
        try {
          var d = JSON.parse(e.data);
          applyQuotes(d.quotes);
          updateHeaderMeta(d);
        } catch (err) {}
      });
      es.onerror = function () {
        es.close();
        setTimeout(connectRealtime, 4000);
      };
      setTimeout(function () {
        if (!armed) startPolling();
      }, 4000);
    } else {
      startPolling();
    }
  }

  function updateHeaderMeta(d) {
    if (!d) return;
    if (d.index !== undefined) setText('index-value', fmt(d.index));
    var rb = byId('regime-badge');
    if (rb && d.regime) {
      rb.textContent = d.regime;
      rb.className = 'badge ' + (d.regime === 'BULL' ? 'badge-up'
        : d.regime === 'BEAR' ? 'badge-down' : 'badge-neutral');
    }
    var fb = byId('feed-badge');
    if (fb && d.feed) {
      fb.textContent = d.feed;
      fb.className = 'badge badge-feed ' + (d.feed.indexOf('LIVE') === 0 ? 'badge-up' : 'badge-neutral');
    }
  }

  function startPolling() {
    if (pollTimer) return;
    pollTimer = setInterval(pollQuotes, 2500);
    pollQuotes();
  }

  function pollQuotes() {
    fetch(url('/api/quotes'), { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (list) {
        if (!list || !list.forEach) return;
        applyQuotes(list.map(function (q) {
          return {
            s: q.symbol, p: q.last, chg: q.change, chgp: q.changePercent,
            h: q.high, l: q.low, v: q.volume
          };
        }));
      }).catch(function () {});
  }

  function applyQuotes(list) {
    if (!list) return;
    list.forEach(function (q) {
      if (!q || !q.s) return;
      prevQuotes[q.s] = quotes[q.s];
      quotes[q.s] = Object.assign({}, quotes[q.s] || {}, q);
    });
    paintRows();
    if (window.TS_PAGE === 'dashboard') paintMovers();
    if (window.TS_PAGE === 'trade') updateOrderPreview();
  }

  function paintRows() {
    var tbody = byId('quote-rows');
    if (!tbody) return;
    Object.keys(quotes).forEach(function (sym) {
      var q = quotes[sym];
      var tr = tbody.querySelector('tr[data-symbol="' + sym + '"]');
      if (!tr) return;
      var priceCell = tr.querySelector('.price');
      var chgCell = tr.querySelector('.chg');
      var chgpCell = tr.querySelector('.chgp');
      var highCell = tr.querySelector('.high');
      var lowCell = tr.querySelector('.low');
      var volCell = tr.querySelector('.vol');
      if (priceCell && q.p !== undefined) {
        priceCell.textContent = fmt(q.p);
        var old = prevQuotes[sym];
        if (old && old.p !== undefined && old.p !== q.p) {
          flash(priceCell, q.p > old.p ? 'up' : 'down');
        }
      }
      if (chgCell && q.chg !== undefined) {
        chgCell.textContent = (q.chg >= 0 ? '+' : '') + fmt(q.chg);
        chgCell.className = 'num chg ' + (q.chg >= 0 ? 'up' : 'down');
      }
      if (chgpCell && q.chgp !== undefined) {
        chgpCell.textContent = (q.chgp >= 0 ? '+' : '') + Number(q.chgp).toFixed(2) + '%';
        chgpCell.className = 'num chgp ' + (q.chgp >= 0 ? 'up' : 'down');
      }
      if (highCell && q.h !== undefined) highCell.textContent = fmt(q.h);
      if (lowCell && q.l !== undefined) lowCell.textContent = fmt(q.l);
      if (volCell && q.v !== undefined) volCell.textContent = fmtInt(q.v);
    });
  }

  function paintMovers() {
    var all = Object.keys(quotes).map(function (k) { return quotes[k]; })
      .filter(function (q) { return q.chgp !== undefined && !isNaN(q.chgp); });
    if (!all.length) return;
    var byChg = all.slice().sort(function (a, b) { return b.chgp - a.chgp; });
    fillMini('top-gainers', byChg.slice(0, 5), false);
    fillMini('top-losers', byChg.slice(-5).reverse(), false);
    var byVol = all.slice().sort(function (a, b) { return (b.v || 0) - (a.v || 0); });
    fillMini('most-active', byVol.slice(0, 5), true);
  }

  function fillMini(id, rows, showVol) {
    var el = byId(id);
    if (!el) return;
    el.innerHTML = rows.map(function (q) {
      var right = showVol
        ? '<span class="num muted">' + fmtInt(q.v) + '</span>'
        : '<span class="num ' + (q.chgp >= 0 ? 'up' : 'down') + '">' +
          (q.chgp >= 0 ? '+' : '') + Number(q.chgp).toFixed(2) + '%</span>';
      return '<div><a href="' + url('/stock/') + q.s + '">' + q.s + '</a>' + right + '</div>';
    }).join('');
  }

  function flash(cell, dir) {
    cell.classList.remove('flash-up', 'flash-down');
    void cell.offsetWidth;
    cell.classList.add(dir === 'up' ? 'flash-up' : 'flash-down');
  }

  /* ---------------- portfolio equity curve ---------------- */

  function initEquityChart() {
    var el = byId('lw-chart');
    if (!el || !window.LightweightCharts) return;
    var eq = window.TS_EQUITY || [];
    equityChart = window.LightweightCharts.createChart(el, {
      layout: { background: { type: 'solid', color: '#11151f' }, textColor: '#8b93a7', fontSize: 11 },
      grid: { vertLines: { color: '#1f2637' }, horzLines: { color: '#1f2637' } },
      rightPriceScale: { borderColor: '#1f2637' },
      timeScale: { borderColor: '#1f2637', timeVisible: true, secondsVisible: false },
      localization: { priceFormatter: function (p) { return '\u20B9' + fmt(p); } },
      width: el.clientWidth || 800,
      height: el.clientHeight || 320
    });
    var series = equityChart.addAreaSeries({
      lineColor: '#4f8cff',
      lineWidth: 2,
      topColor: 'rgba(79,140,255,.32)',
      bottomColor: 'rgba(79,140,255,0.02)'
    });
    if (eq && eq.length) {
      series.setData(eq.map(function (p) { return { time: p.time, value: p.value }; }));
      equityChart.timeScale().fitContent();
    }
  }

  /* ---------------- order ticket ---------------- */

  function orderTypeChanged() {
    var tEl = byId('type');
    if (!tEl) return;
    var t = tEl.value;
    ['limit-row', 'stop-row', 'trail-row'].forEach(function (id) {
      var r = byId(id);
      if (r) r.classList.add('hidden');
    });
    if (t === 'LIMIT') showRow('limit-row');
    if (t === 'STOP') showRow('stop-row');
    if (t === 'STOP_LIMIT') { showRow('limit-row'); showRow('stop-row'); }
    if (t === 'TRAILING_STOP') showRow('trail-row');
    updateOrderPreview();
  }

  function showRow(id) { var el = byId(id); if (el) el.classList.remove('hidden'); }

  function updateOrderPreview() {
    var symSel = byId('symbol');
    var qtyIn = byId('qty');
    var box = byId('est-box');
    if (!symSel || !qtyIn || !box) return;
    var opt = symSel.options[symSel.selectedIndex];
    var sym = symSel.value;
    var live = quotes[sym];
    var price = live && live.p ? live.p : parseFloat(opt.getAttribute('data-last') || '0');
    var chgp = live && live.chgp !== undefined ? live.chgp : parseFloat(opt.getAttribute('data-chgp') || '0');
    var high = live && live.h ? live.h : parseFloat(opt.getAttribute('data-high') || '0');
    var low = live && live.l ? live.l : parseFloat(opt.getAttribute('data-low') || '0');
    var vol = live && live.v !== undefined ? live.v : parseInt(opt.getAttribute('data-vol') || '0', 10);
    var held = opt.getAttribute('data-held') || '0';

    var qty = parseInt(qtyIn.value, 10) || 0;
    var gross = price * qty;
    var comm = qty > 0 ? Math.max(5.0, gross * 0.0005) : 0;
    box.innerHTML = 'Est. gross: <strong>\u20B9' + fmt(gross) +
      '</strong> &middot; Brokerage: <strong>\u20B9' + fmt(comm) +
      '</strong> &middot; Total: <strong>\u20B9' + fmt(gross + comm) + '</strong>';

    setText('qq-sym', sym + ' (' + (opt.getAttribute('data-sector') || '') + ')');
    setText('qq-last', '\u20B9' + fmt(price));
    var chgEl = byId('qq-chg');
    if (chgEl) {
      chgEl.textContent = (chgp >= 0 ? '+' : '') + Number(chgp).toFixed(2) + '%';
      chgEl.className = 'num ' + (chgp >= 0 ? 'up' : 'down');
    }
    setText('qq-range', '\u20B9' + fmt(low) + ' – \u20B9' + fmt(high));
    setText('qq-vol', fmtInt(vol));
    setText('qq-held', held + ' shares');
  }

  /* ---------------- market screener filter ---------------- */

  function initMarketFilters() {
    var search = byId('mkt-search');
    var activeSector = 'ALL';
    function applyFilter() {
      var term = search ? search.value.trim().toLowerCase() : '';
      document.querySelectorAll('#quote-rows tr').forEach(function (tr) {
        var hay = (tr.getAttribute('data-search') || '').toLowerCase();
        var sec = tr.getAttribute('data-sector') || '';
        var matchText = !term || hay.indexOf(term) !== -1;
        var matchSector = activeSector === 'ALL' || sec === activeSector;
        tr.style.display = (matchText && matchSector) ? '' : 'none';
      });
    }
    if (search) search.addEventListener('input', applyFilter);
    document.querySelectorAll('#sector-chips .chip').forEach(function (btn) {
      btn.addEventListener('click', function () {
        document.querySelectorAll('#sector-chips .chip').forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        activeSector = btn.getAttribute('data-sector') || 'ALL';
        applyFilter();
      });
    });
  }

  /* ---------------- utils ---------------- */

  function byId(id) { return document.getElementById(id); }
  function setText(id, t) { var e = byId(id); if (e) e.textContent = t; }

  function fmt(x) {
    var n = Number(x || 0);
    return n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fmtInt(x) {
    x = Number(x || 0);
    if (x >= 1e7) return (x / 1e7).toFixed(2) + 'Cr';
    if (x >= 1e5) return (x / 1e5).toFixed(2) + 'L';
    if (x >= 1e3) return (x / 1e3).toFixed(1) + 'k';
    return String(Math.round(x));
  }

  /* ---------------- entry point ---------------- */

  window.TS = {
    init: function (page, ctx) {
      window.TS_PAGE = page;
      if (ctx !== undefined) CTX = ctx;
      window.TS_CTX = CTX;
      if (page === 'dashboard' || page === 'market' || page === 'trade' || page === 'watchlist') {
        connectRealtime();
      }
      if (page === 'portfolio') initEquityChart();
      if (page === 'trade') {
        orderTypeChanged();
        var symSel = byId('symbol');
        var qtyIn = byId('qty');
        if (symSel) symSel.addEventListener('change', updateOrderPreview);
        if (qtyIn) qtyIn.addEventListener('input', updateOrderPreview);
      }
      if (page === 'market') initMarketFilters();

      window.addEventListener('resize', function () {
        if (equityChart && byId('lw-chart')) {
          equityChart.applyOptions({ width: byId('lw-chart').clientWidth });
        }
      });
    },
    orderTypeChanged: orderTypeChanged
  };
})();
