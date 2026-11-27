<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${quote.symbol} · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="market" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>${quote.symbol} <span class="muted h-sub"><c:out value="${quote.name}"/></span></h1>
        <p class="muted">${quote.sector} &middot; Beta ${quote.beta} &middot; Mkt Cap ₹<fmt:formatNumber value="${quote.marketCapCr}" pattern="#,##0"/> Cr</p>
      </div>
      <div class="index-box">
        <span class="muted small">LAST TRADED</span><br>
        <span id="last-price" class="index-value">₹<fmt:formatNumber value="${quote.last}" pattern="#,##0.00"/></span>
        <span id="chg-badge" class="badge ${quote.changePercent >= 0 ? 'badge-up' : 'badge-down'}">
          ${quote.changePercent >= 0 ? '+' : ''}<fmt:formatNumber value="${quote.changePercent}" pattern="0.00"/>%
        </span><br>
        <span id="feed-badge" class="badge badge-feed">${feedLabel}</span>
      </div>
    </div>

    <div class="card chart-card">
      <div class="card-head chart-toolbar">
        <div id="tf-group" class="tf-group">
          <button type="button" class="tf-btn" data-tf="1m">1D</button>
          <button type="button" class="tf-btn" data-tf="5m">5D</button>
          <button type="button" class="tf-btn active" data-tf="1d">1M</button>
          <button type="button" class="tf-btn" data-tf="1w">6M</button>
          <button type="button" class="tf-btn" data-tf="1mo">1Y</button>
        </div>
        <div id="ind-group" class="tf-group">
          <button type="button" class="tf-btn active" data-ind="sma">SMA 20</button>
          <button type="button" class="tf-btn" data-ind="ema">EMA 20</button>
          <button type="button" class="tf-btn" data-ind="bb">Bollinger</button>
          <button type="button" class="tf-btn" data-ind="vwap">VWAP</button>
        </div>
        <div class="chart-legend">
          <span>O <b id="lg-o">—</b></span>
          <span>H <b id="lg-h">—</b></span>
          <span>L <b id="lg-l">—</b></span>
          <span>C <b id="lg-c">—</b></span>
          <span>VOL <b id="lg-v">—</b></span>
        </div>
      </div>
      <div id="chart" class="lw-chart"></div>
      <p class="muted small pad">Hover any candle for OHLC + volume &middot; scroll to zoom &middot; drag to pan &middot; toggle overlays above &middot; live price line follows SSE ticks</p>
    </div>

    <div class="grid two-col">
      <div class="card">
        <div class="card-head">
          <h2>Technical Analysis</h2>
          <span class="badge badge-signal ${analysis.score >= 15 ? 'badge-up' : analysis.score <= -15 ? 'badge-down' : 'badge-neutral'}">${analysis.compositeSignal}</span>
        </div>
        <div class="score-bar-wrap">
          <span class="small down">-100</span>
          <div class="score-track">
            <div class="score-marker" style="left: ${(analysis.score + 100) / 2}%"></div>
          </div>
          <span class="small up">+100</span>
          <span class="muted small">Score: <strong>${analysis.score}</strong></span>
        </div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>Indicator</th><th class="num">Value</th><th>Vote</th><th class="num w-col">Weight</th><th>Interpretation</th></tr></thead>
            <tbody>
              <c:forEach items="${analysis.readings}" var="r">
                <tr>
                  <td><strong>${r.name}</strong></td>
                  <td class="num">${r.value}</td>
                  <td><span class="badge ${r.vote == 'BUY' ? 'badge-up' : r.vote == 'SELL' ? 'badge-down' : 'badge-neutral'}">${r.vote}</span></td>
                  <td class="num w-col"><fmt:formatNumber value="${r.weight * 100}" maxFractionDigits="0"/>%</td>
                  <td class="muted small"><c:out value="${r.note}"/></td>
                </tr>
              </c:forEach>
            </tbody>
          </table>
        </div>
        <p class="muted small pad">${analysis.barsAnalyzed} historical OHLCV bars analyzed &middot; computed server-side in pure Java</p>
      </div>

      <div class="card">
        <div class="card-head"><h2>Quote &amp; Quick Actions</h2></div>
        <table class="table kv-table">
          <tr><td>Previous close</td><td class="num">₹<fmt:formatNumber value="${quote.prevClose}" pattern="#,##0.00"/></td></tr>
          <tr><td>Day high</td><td class="num">₹<fmt:formatNumber value="${quote.high}" pattern="#,##0.00"/></td></tr>
          <tr><td>Day low</td><td class="num">₹<fmt:formatNumber value="${quote.low}" pattern="#,##0.00"/></td></tr>
          <tr><td>Volume</td><td class="num"><fmt:formatNumber value="${quote.volume}" pattern="#,##0"/></td></tr>
          <tr><td>Latest news</td><td><c:out value="${empty quote.news ? 'No active headlines' : quote.news}"/></td></tr>
        </table>
        <div class="btn-row" style="margin-top:16px; flex-wrap:wrap;">
          <a class="btn btn-primary" href="${pageContext.request.contextPath}/trade?symbol=${quote.symbol}">Buy ${quote.symbol}</a>
          <a class="btn btn-danger" href="${pageContext.request.contextPath}/trade?symbol=${quote.symbol}&amp;side=SELL">Sell ${quote.symbol}</a>
          <form method="post" action="${pageContext.request.contextPath}/watchlist/add" class="inline-form">
            <input type="hidden" name="csrf" value="${csrf}">
            <input type="hidden" name="symbol" value="${quote.symbol}">
            <button class="btn btn-ghost" type="submit">+ Watchlist</button>
          </form>
        </div>
      </div>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Paper trading. Real NSE data with simulation fallback. Not investment advice.</span>
  </footer>
  <script src="${pageContext.request.contextPath}/js/lightweight-charts.standalone.production.js"></script>
  <script>
    window.TS_CTX='${pageContext.request.contextPath}';
    window.TS_SYMBOL='${quote.symbol}';
    window.TS_LAST=${quote.prevClose};
    window.TS_CANDLES=${candlesJson};
  </script>
  <script src="${pageContext.request.contextPath}/js/chart.js" defer></script>
</body>
</html>
