/* TradeSense chart terminal — TradingView Lightweight Charts v4 */
(function () {
  'use strict';

  var CTX = window.TS_CTX || '';
  var SYM = window.TS_SYMBOL;
  var LAST = window.TS_LAST;
  var FALLBACK = Array.isArray(window.TS_CANDLES) ? window.TS_CANDLES : [];

  var container = document.getElementById('chart');
  if (!window.LightweightCharts || !container) return;

  var chart = LightweightCharts.createChart(container, {
    layout: {
      background: { type: 'solid', color: '#0b0e14' },
      textColor: '#8b93a7',
      fontSize: 12
    },
    grid: {
      vertLines: { color: 'rgba(31, 38, 55, 0.6)' },
      horzLines: { color: 'rgba(31, 38, 55, 0.6)' }
    },
    crosshair: {
      mode: LightweightCharts.CrosshairMode.Normal,
      vertLine: { color: '#4f8cff', width: 1, style: 2, labelBackgroundColor: '#1f2637' },
      horzLine: { color: '#4f8cff', width: 1, style: 2, labelBackgroundColor: '#1f2637' }
    },
    rightPriceScale: { borderColor: '#1f2637' },
    timeScale: { borderColor: '#1f2637', timeVisible: true, secondsVisible: false },
    localization: {
      priceFormatter: function (p) { return '\u20B9' + fmt(p); }
    },
    width: container.clientWidth || 900,
    height: container.clientHeight || 420
  });

  var candleSeries = chart.addCandlestickSeries({
    upColor: '#22c55e', downColor: '#ef4444',
    borderUpColor: '#22c55e', borderDownColor: '#ef4444',
    wickUpColor: '#22c55e', wickDownColor: '#ef4444'
  });

  var volumeSeries = chart.addHistogramSeries({
    priceFormat: { type: 'volume' },
    priceScaleId: 'vol',
    color: '#263046'
  });
  chart.priceScale('vol').applyOptions({
    scaleMargins: { top: 0.82, bottom: 0 }
  });

  var overlays = { sma: null, ema: null, bbU: null, bbL: null, vwap: null };

  chart.subscribeCrosshairMove(function (param) {
    if (!param.time || !param.seriesData.get(candleSeries)) {
      if (currentData.length) {
        var last = currentData[currentData.length - 1];
        setLegend({ o: last.open, h: last.high, l: last.low, c: last.close, v: last.volume, up: last.close >= last.open });
      } else {
        setLegend(null);
      }
      return;
    }
    var d = param.seriesData.get(candleSeries);
    var v = param.seriesData.get(volumeSeries);
    setLegend({ o: d.open, h: d.high, l: d.low, c: d.close, v: v ? v.value : null, up: d.close >= d.open });
  });

  function setLegend(x) {
    var lo = document.getElementById('lg-o');
    var lh = document.getElementById('lg-h');
    var ll = document.getElementById('lg-l');
    var lc = document.getElementById('lg-c');
    var lv = document.getElementById('lg-v');
    if (!lo) return;
    if (!x) {
      lo.textContent = lh.textContent = ll.textContent = lc.textContent = lv.textContent = '\u2014';
      [lo, lh, ll, lc].forEach(function (el) { el.className = ''; });
      return;
    }
    lo.textContent = fmt(x.o); lh.textContent = fmt(x.h);
    ll.textContent = fmt(x.l); lc.textContent = fmt(x.c);
    lv.textContent = x.v ? fmtInt(x.v) : '\u2014';
    var cls = x.up ? 'up' : 'down';
    [lo, lh, ll, lc].forEach(function (el) { el.className = cls; });
  }

  var TF_MAP = {
    '1m':  { range: '1d',  interval: '5m',  fallbackSlice: 30  },
    '5m':  { range: '5d',  interval: '15m', fallbackSlice: 45  },
    '1d':  { range: '1mo', interval: '1d',  fallbackSlice: 30  },
    '1w':  { range: '6mo', interval: '1d',  fallbackSlice: 130 },
    '1mo': { range: '1y',  interval: '1d',  fallbackSlice: 260 }
  };

  var currentTf = '1d';
  var currentData = [];

  function renderSeries(data) {
    if (!data || !data.length) return;
    currentData = data;
    candleSeries.setData(data);
    volumeSeries.setData(data.map(function (d) {
      return {
        time: d.time,
        value: d.volume || 0,
        color: d.close >= d.open ? 'rgba(34,197,94,0.35)' : 'rgba(239,68,68,0.35)'
      };
    }));
    var last = data[data.length - 1];
    setLegend({ o: last.open, h: last.high, l: last.low, c: last.close, v: last.volume, up: last.close >= last.open });
    chart.timeScale().fitContent();
    computeOverlays();
  }

  function load(tf) {
    currentTf = tf;
    var m = TF_MAP[tf] || TF_MAP['1d'];
    // Render SSR DB candles immediately so chart is never blank
    if (FALLBACK.length) {
      renderSeries(FALLBACK.slice(-m.fallbackSlice));
    }
    fetch(CTX + '/api/ohlc/' + SYM + '?range=' + m.range + '&interval=' + m.interval, { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (Array.isArray(data) && data.length) {
          renderSeries(data);
        }
      })
      .catch(function () {});
  }

  function sma(pts, n) {
    var out = [], sum = 0;
    for (var i = 0; i < pts.length; i++) {
      sum += pts[i].close;
      if (i >= n) sum -= pts[i - n].close;
      if (i >= n - 1) out.push({ time: pts[i].time, value: sum / n });
    }
    return out;
  }

  function ema(pts, n) {
    var out = [], prev = null, k = 2 / (n + 1);
    for (var i = 0; i < pts.length; i++) {
      prev = prev === null ? pts[i].close : pts[i].close * k + prev * (1 - k);
      if (i >= n - 1) out.push({ time: pts[i].time, value: prev });
    }
    return out;
  }

  function bollinger(pts, n, k) {
    var up = [], lo = [], sum = 0, sumSq = 0;
    for (var i = 0; i < pts.length; i++) {
      sum += pts[i].close; sumSq += pts[i].close * pts[i].close;
      if (i >= n) { sum -= pts[i - n].close; sumSq -= pts[i - n].close * pts[i - n].close; }
      if (i >= n - 1) {
        var mean = sum / n;
        var sd = Math.sqrt(Math.max(0, sumSq / n - mean * mean));
        up.push({ time: pts[i].time, value: mean + k * sd });
        lo.push({ time: pts[i].time, value: mean - k * sd });
      }
    }
    return { up: up, lo: lo };
  }

  function vwapPts(pts) {
    var out = [], pv = 0, vv = 0;
    for (var i = 0; i < pts.length; i++) {
      var tp = (pts[i].high + pts[i].low + pts[i].close) / 3;
      var v = pts[i].volume || 1;
      pv += tp * v; vv += v;
      out.push({ time: pts[i].time, value: pv / vv });
    }
    return out;
  }

  function computeOverlays() {
    clearOverlays();
    var active = activeInds();
    if (!currentData.length) return;
    if (active.sma && currentData.length >= 20) {
      overlays.sma = chart.addLineSeries({ color: '#4f8cff', lineWidth: 1.5, priceLineVisible: false });
      overlays.sma.setData(sma(currentData, 20));
    }
    if (active.ema && currentData.length >= 20) {
      overlays.ema = chart.addLineSeries({ color: '#f59e0b', lineWidth: 1.5, priceLineVisible: false });
      overlays.ema.setData(ema(currentData, 20));
    }
    if (active.bb && currentData.length >= 20) {
      var bb = bollinger(currentData, 20, 2);
      overlays.bbU = chart.addLineSeries({ color: 'rgba(139,147,167,0.75)', lineWidth: 1, priceLineVisible: false });
      overlays.bbU.setData(bb.up);
      overlays.bbL = chart.addLineSeries({ color: 'rgba(139,147,167,0.75)', lineWidth: 1, priceLineVisible: false });
      overlays.bbL.setData(bb.lo);
    }
    if (active.vwap) {
      overlays.vwap = chart.addLineSeries({ color: '#a855f7', lineWidth: 1.5, priceLineVisible: false });
      overlays.vwap.setData(vwapPts(currentData));
    }
  }

  function clearOverlays() {
    ['sma', 'ema', 'bbU', 'bbL', 'vwap'].forEach(function (k) {
      if (overlays[k]) {
        try { chart.removeSeries(overlays[k]); } catch (e) {}
        overlays[k] = null;
      }
    });
  }

  function activeInds() {
    var out = {};
    document.querySelectorAll('#ind-group .tf-btn').forEach(function (b) {
      if (b.classList.contains('active')) out[b.dataset.ind] = true;
    });
    return out;
  }

  var priceLine = null;
  function updateLive(p) {
    if (typeof p !== 'number' || isNaN(p)) return;
    if (priceLine) candleSeries.removePriceLine(priceLine);
    priceLine = candleSeries.createPriceLine({
      price: p, color: '#4f8cff', lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: 'live'
    });
    var el = document.getElementById('last-price');
    if (el) el.textContent = '\u20B9' + fmt(p);
    var cb = document.getElementById('chg-badge');
    if (cb) {
      var openRef = LAST || p;
      var diff = p - openRef;
      var pct = openRef ? diff / openRef * 100 : 0;
      cb.textContent = (pct >= 0 ? '+' : '') + pct.toFixed(2) + '%';
      cb.className = 'badge ' + (diff >= 0 ? 'badge-up' : 'badge-down');
    }
  }

  function startRealtime() {
    if (window.EventSource) {
      var es = new EventSource(CTX + '/stream/market');
      es.addEventListener('tick', function (e) {
        try {
          var d = JSON.parse(e.data);
          var me = (d.quotes || []).filter(function (q) { return q.s === SYM; })[0];
          if (me) updateLive(me.p);
          var fb = document.getElementById('feed-badge');
          if (fb && d.feed) {
            fb.textContent = d.feed;
            fb.className = 'badge badge-feed ' + (d.feed.indexOf('LIVE') === 0 ? 'badge-up' : 'badge-neutral');
          }
        } catch (err) {}
      });
      es.onerror = function () { es.close(); setTimeout(startRealtime, 4000); };
    }
  }

  document.querySelectorAll('#tf-group .tf-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('#tf-group .tf-btn').forEach(function (x) { x.classList.remove('active'); });
      b.classList.add('active');
      load(b.dataset.tf);
    });
  });

  document.querySelectorAll('#ind-group .tf-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      b.classList.toggle('active');
      computeOverlays();
    });
  });

  window.addEventListener('resize', function () {
    chart.applyOptions({ width: container.clientWidth });
  });

  function fmt(x) {
    return Number(x || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fmtInt(x) {
    if (x >= 1e7) return (x / 1e7).toFixed(2) + 'Cr';
    if (x >= 1e5) return (x / 1e5).toFixed(2) + 'L';
    if (x >= 1e3) return (x / 1e3).toFixed(1) + 'k';
    return String(Math.round(x));
  }

  load(currentTf);
  startRealtime();
})();
