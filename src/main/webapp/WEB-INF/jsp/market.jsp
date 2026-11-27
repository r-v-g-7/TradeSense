<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Market Screener · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="market" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Market Screener</h1>
        <p class="muted">20 NSE equities &middot; <span id="feed-badge" class="badge badge-feed">${feedLabel}</span></p>
      </div>
      <input id="mkt-search" type="search" class="input search" placeholder="Search symbol, company, sector...">
    </div>

    <div class="chip-bar" id="sector-chips">
      <button type="button" class="chip active" data-sector="ALL">All Sectors</button>
      <button type="button" class="chip" data-sector="IT">IT</button>
      <button type="button" class="chip" data-sector="Banking">Banking</button>
      <button type="button" class="chip" data-sector="Energy">Energy</button>
      <button type="button" class="chip" data-sector="Telecom">Telecom</button>
      <button type="button" class="chip" data-sector="FMCG">FMCG</button>
      <button type="button" class="chip" data-sector="Auto">Auto</button>
      <button type="button" class="chip" data-sector="Pharma">Pharma</button>
      <button type="button" class="chip" data-sector="Metals">Metals</button>
      <button type="button" class="chip" data-sector="Infrastructure">Infrastructure</button>
    </div>

    <div class="card">
      <div class="table-wrap">
        <table class="table" id="quote-table">
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Company</th>
              <th>Sector</th>
              <th class="num">Last (₹)</th>
              <th class="num">Chg%</th>
              <th class="num">High</th>
              <th class="num">Low</th>
              <th class="num">Volume</th>
              <th class="num">Mkt Cap (Cr)</th>
              <th></th>
            </tr>
          </thead>
          <tbody id="quote-rows">
            <c:forEach items="${quotes}" var="q">
              <tr data-symbol="${q.symbol}" data-sector="${q.sector}" data-search="${q.symbol} ${q.name} ${q.sector}">
                <td class="sym"><a href="${pageContext.request.contextPath}/stock/${q.symbol}">${q.symbol}</a></td>
                <td class="name"><c:out value="${q.name}"/></td>
                <td><span class="badge badge-sector">${q.sector}</span></td>
                <td class="num price"><fmt:formatNumber value="${q.last}" pattern="#,##0.00"/></td>
                <td class="num chgp ${q.changePercent >= 0 ? 'up' : 'down'}">${q.changePercent >= 0 ? '+' : ''}<fmt:formatNumber value="${q.changePercent}" pattern="0.00"/>%</td>
                <td class="num high"><fmt:formatNumber value="${q.high}" pattern="#,##0.00"/></td>
                <td class="num low"><fmt:formatNumber value="${q.low}" pattern="#,##0.00"/></td>
                <td class="num vol"><fmt:formatNumber value="${q.volume}" pattern="#,##0"/></td>
                <td class="num"><fmt:formatNumber value="${q.marketCapCr}" pattern="#,##0"/></td>
                <td class="num"><a class="btn btn-ghost sm" href="${pageContext.request.contextPath}/trade?symbol=${q.symbol}">Trade</a></td>
              </tr>
            </c:forEach>
          </tbody>
        </table>
      </div>
      <p class="muted small pad">Prices stream live via SSE. Click any symbol for candlestick charts and 9-indicator server-side technical analysis.</p>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
  <script>window.TS_CTX='${pageContext.request.contextPath}';</script>
  <script src="${pageContext.request.contextPath}/js/app.js" defer></script>
  <script>
    (function boot(){ if (window.TS && window.TS.init) { TS.init('market'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
