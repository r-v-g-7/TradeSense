<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Portfolio · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="portfolio" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Portfolio Analytics</h1>
        <p class="muted">Marked to market in real time &middot; Average-cost accounting</p>
      </div>
      <div class="btn-row">
        <a href="${pageContext.request.contextPath}/trades" class="btn btn-ghost sm">Trade History (${p.tradeCount})</a>
        <a href="${pageContext.request.contextPath}/portfolio/export" class="btn btn-primary sm">Export Trades CSV</a>
      </div>
    </div>

    <div class="grid stats-grid">
      <div class="card stat-card">
        <span class="muted small">Total Equity</span>
        <div class="big-num">₹<fmt:formatNumber value="${p.equity}" pattern="#,##0.00"/></div>
        <span class="small ${p.returnPct >= 0 ? 'up' : 'down'}">${p.returnPct >= 0 ? '+' : ''}<fmt:formatNumber value="${p.returnPct}" pattern="0.00"/>% vs ₹10L start</span>
      </div>
      <div class="card stat-card">
        <span class="muted small">Cash Balance</span>
        <div class="big-num">₹<fmt:formatNumber value="${p.cash}" pattern="#,##0.00"/></div>
        <span class="muted small">Deployable buying power</span>
      </div>
      <div class="card stat-card">
        <span class="muted small">Unrealized P&amp;L</span>
        <div class="big-num ${p.unrealizedPnl >= 0 ? 'up' : 'down'}">${p.unrealizedPnl >= 0 ? '+' : ''}₹<fmt:formatNumber value="${p.unrealizedPnl}" pattern="#,##0.00"/></div>
        <span class="muted small">Open positions (₹<fmt:formatNumber value="${p.marketValue}" pattern="#,##0.00"/>)</span>
      </div>
      <div class="card stat-card">
        <span class="muted small">Realized P&amp;L</span>
        <div class="big-num ${p.realizedPnl >= 0 ? 'up' : 'down'}">${p.realizedPnl >= 0 ? '+' : ''}₹<fmt:formatNumber value="${p.realizedPnl}" pattern="#,##0.00"/></div>
        <span class="muted small">Closed trades net of brokerage</span>
      </div>
    </div>

    <div class="grid two-col">
      <div class="card">
        <div class="card-head">
          <h2>Open Holdings</h2>
          <a href="${pageContext.request.contextPath}/trade" class="link ml-auto">+ New order</a>
        </div>
        <c:choose>
          <c:when test="${empty p.holdings}">
            <p class="empty">No open positions yet. <a class="link" href="${pageContext.request.contextPath}/trade">Place your first trade &rarr;</a></p>
          </c:when>
          <c:otherwise>
            <div class="table-wrap">
              <table class="table">
                <thead>
                  <tr><th>Symbol</th><th class="num">Qty</th><th class="num">Avg Cost</th><th class="num">Last</th><th class="num">Mkt Value</th><th class="num">Unreal P&amp;L</th><th class="num">P&amp;L%</th><th class="num">Wt%</th><th></th></tr>
                </thead>
                <tbody>
                  <c:forEach items="${p.holdings}" var="h">
                    <tr>
                      <td class="sym"><a href="${pageContext.request.contextPath}/stock/${h.symbol}">${h.symbol}</a></td>
                      <td class="num">${h.qty}</td>
                      <td class="num">₹<fmt:formatNumber value="${h.avgCost}" pattern="#,##0.00"/></td>
                      <td class="num">₹<fmt:formatNumber value="${h.last}" pattern="#,##0.00"/></td>
                      <td class="num">₹<fmt:formatNumber value="${h.marketValue}" pattern="#,##0.00"/></td>
                      <td class="num ${h.unrealizedPnl >= 0 ? 'up' : 'down'}">${h.unrealizedPnl >= 0 ? '+' : ''}₹<fmt:formatNumber value="${h.unrealizedPnl}" pattern="#,##0.00"/></td>
                      <td class="num ${h.unrealizedPnl >= 0 ? 'up' : 'down'}">${h.unrealizedPct >= 0 ? '+' : ''}<fmt:formatNumber value="${h.unrealizedPct}" pattern="0.00"/>%</td>
                      <td class="num muted"><fmt:formatNumber value="${h.weightPct}" pattern="0.0"/>%</td>
                      <td class="num"><a class="btn btn-ghost sm" href="${pageContext.request.contextPath}/trade?symbol=${h.symbol}&amp;side=SELL">Sell</a></td>
                    </tr>
                  </c:forEach>
                </tbody>
              </table>
            </div>
          </c:otherwise>
        </c:choose>
      </div>

      <div>
        <div class="card">
          <div class="card-head"><h2>Risk &amp; Performance</h2></div>
          <table class="table kv-table">
            <tr><td>Period return</td><td class="num">${empty p.periodReturn ? '0.00' : p.periodReturn}%</td></tr>
            <tr><td>Sharpe (per-snapshot)</td><td class="num"><fmt:formatNumber value="${p.sharpe}" pattern="0.00"/></td></tr>
            <tr><td>Max drawdown</td><td class="num"><fmt:formatNumber value="${p.maxDrawdown}" pattern="0.00"/>%</td></tr>
            <tr><td>Win rate (closed)</td><td class="num"><fmt:formatNumber value="${p.winRate}" pattern="0.0"/>%</td></tr>
            <tr><td>Executed fills</td><td class="num">${p.tradeCount}</td></tr>
            <tr><td>Equity snapshots</td><td class="num">${p.points}</td></tr>
          </table>
        </div>
        <div class="card">
          <div class="card-head"><h2>Sector Allocation</h2></div>
          <c:choose>
            <c:when test="${empty p.sectorAllocation}">
              <p class="muted small">Hold positions to view sector exposure.</p>
            </c:when>
            <c:otherwise>
              <c:forEach items="${p.sectorAllocation}" var="s">
                <div class="alloc-row">
                  <span>${s.sector}</span>
                  <div class="alloc-bar-wrap"><div class="alloc-bar" style="width:${s.pctOfMv}%"></div></div>
                  <span class="num small"><fmt:formatNumber value="${s.pctOfMv}" pattern="0.0"/>% (₹<fmt:formatNumber value="${s.value}" pattern="#,##0"/>)</span>
                </div>
              </c:forEach>
            </c:otherwise>
          </c:choose>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>Equity Curve</h2>
        <span class="muted small">${p.points} recorded snapshots (on every fill + every 30s)</span>
      </div>
      <div id="lw-chart" class="lw-chart equity-chart"></div>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
  <script>window.TS_EQUITY = ${p.equityCurveJson};</script>
  <script>window.TS_CTX='${pageContext.request.contextPath}';</script>
  <script src="${pageContext.request.contextPath}/js/lightweight-charts.standalone.production.js"></script>
  <script src="${pageContext.request.contextPath}/js/app.js" defer></script>
  <script>
    (function boot(){ if (window.TS && window.TS.init) { TS.init('portfolio'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
