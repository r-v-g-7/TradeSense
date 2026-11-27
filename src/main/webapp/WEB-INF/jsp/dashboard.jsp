<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Dashboard · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="dashboard" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Trading Cockpit</h1>
        <p class="muted">Welcome back, <c:out value="${sessionScope.fullName}"/>. Regime:
          <span id="regime-badge" class="badge ${regime == 'BULL' ? 'badge-up' : regime == 'BEAR' ? 'badge-down' : 'badge-neutral'}">${regime}</span>
        </p>
      </div>
      <div class="index-box">
        <span class="muted small">TS-20 INDEX</span><br>
        <span id="index-value" class="index-value"><fmt:formatNumber value="${indexValue}" pattern="#,##0.00"/></span><br>
        <span id="feed-badge" class="badge badge-feed">${feedLabel}</span>
      </div>
    </div>

    <c:if test="${not empty pf and empty pf.error}">
      <div class="grid stats-grid kpi-strip">
        <div class="card stat-card">
          <span class="muted small">Total Equity</span>
          <div class="big-num">₹<fmt:formatNumber value="${pf.equity}" pattern="#,##0.00"/></div>
          <span class="small ${pf.returnPct >= 0 ? 'up' : 'down'}">${pf.returnPct >= 0 ? '+' : ''}<fmt:formatNumber value="${pf.returnPct}" pattern="0.00"/>% all-time</span>
        </div>
        <div class="card stat-card">
          <span class="muted small">Available Cash</span>
          <div class="big-num">₹<fmt:formatNumber value="${pf.cash}" pattern="#,##0.00"/></div>
          <a href="${pageContext.request.contextPath}/trade" class="link">Place order &rarr;</a>
        </div>
        <div class="card stat-card">
          <span class="muted small">Total P&amp;L</span>
          <div class="big-num ${pf.totalPnl >= 0 ? 'up' : 'down'}">${pf.totalPnl >= 0 ? '+' : ''}₹<fmt:formatNumber value="${pf.totalPnl}" pattern="#,##0.00"/></div>
          <a href="${pageContext.request.contextPath}/portfolio" class="link">Portfolio analytics &rarr;</a>
        </div>
        <div class="card stat-card">
          <span class="muted small">Unread Alerts</span>
          <div class="big-num">${unread}</div>
          <a href="${pageContext.request.contextPath}/notifications" class="link">Open notifications &rarr;</a>
        </div>
      </div>
    </c:if>

    <div class="grid three-col" id="movers">
      <div class="card stat-card">
        <span class="muted small">Top Gainers</span>
        <div id="top-gainers" class="mini-list"></div>
      </div>
      <div class="card stat-card">
        <span class="muted small">Top Losers</span>
        <div id="top-losers" class="mini-list"></div>
      </div>
      <div class="card stat-card">
        <span class="muted small">Most Active (Volume)</span>
        <div id="most-active" class="mini-list"></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>Live NSE Market Tape</h2>
        <span class="live-dot" title="Streaming via SSE"></span>
        <span class="muted small">real-time push via Server-Sent Events (~1.5s)</span>
        <a href="${pageContext.request.contextPath}/market" class="link ml-auto">Full screener &rarr;</a>
      </div>
      <div class="table-wrap">
        <table class="table" id="quote-table">
          <thead>
            <tr><th>Symbol</th><th>Sector</th><th class="num">Last (₹)</th><th class="num">Chg</th><th class="num">Chg%</th><th class="num">High</th><th class="num">Low</th><th class="num">Volume</th><th></th></tr>
          </thead>
          <tbody id="quote-rows">
            <c:forEach items="${quotes}" var="q">
              <tr data-symbol="${q.symbol}">
                <td class="sym"><a href="${pageContext.request.contextPath}/stock/${q.symbol}">${q.symbol}</a></td>
                <td><span class="badge badge-sector">${q.sector}</span></td>
                <td class="num price"><fmt:formatNumber value="${q.last}" pattern="#,##0.00"/></td>
                <td class="num chg ${q.change >= 0 ? 'up' : 'down'}">${q.change >= 0 ? '+' : ''}<fmt:formatNumber value="${q.change}" pattern="0.00"/></td>
                <td class="num chgp ${q.changePercent >= 0 ? 'up' : 'down'}">${q.changePercent >= 0 ? '+' : ''}<fmt:formatNumber value="${q.changePercent}" pattern="0.00"/>%</td>
                <td class="num high"><fmt:formatNumber value="${q.high}" pattern="#,##0.00"/></td>
                <td class="num low"><fmt:formatNumber value="${q.low}" pattern="#,##0.00"/></td>
                <td class="num vol"><fmt:formatNumber value="${q.volume}" pattern="#,##0"/></td>
                <td class="num"><a class="btn btn-ghost sm" href="${pageContext.request.contextPath}/trade?symbol=${q.symbol}">Trade</a></td>
              </tr>
            </c:forEach>
          </tbody>
        </table>
      </div>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
  <script>window.TS_CTX='${pageContext.request.contextPath}';</script>
  <script src="${pageContext.request.contextPath}/js/app.js" defer></script>
  <script>
    (function boot(){ if (window.TS && window.TS.init) { TS.init('dashboard'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
