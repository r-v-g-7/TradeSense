<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Watchlist &amp; Alerts · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="watchlist" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Watchlist &amp; Price Alerts</h1>
        <p class="muted">Server-side price alerts are evaluated automatically on every market tick</p>
      </div>
    </div>

    <c:if test="${not empty error}">
      <div class="alert alert-error"><c:out value="${error}"/></div>
    </c:if>
    <c:if test="${not empty success}">
      <div class="alert alert-success"><c:out value="${success}"/></div>
    </c:if>

    <div class="card">
      <div class="card-head"><h2>My Watchlist</h2><span class="live-dot"></span></div>
      <c:choose>
        <c:when test="${empty symbols}">
          <p class="empty">Nothing watched yet. Add a symbol below.</p>
        </c:when>
        <c:otherwise>
          <div class="table-wrap">
            <table class="table">
              <thead><tr><th>Symbol</th><th>Company</th><th class="num">Last (₹)</th><th class="num">Chg%</th><th class="num">Volume</th><th></th></tr></thead>
              <tbody id="quote-rows">
                <c:forEach items="${symbols}" var="sym">
                  <c:set var="q" value="${quoteMap[sym]}"/>
                  <tr data-symbol="${sym}">
                    <td class="sym"><a href="${pageContext.request.contextPath}/stock/${sym}">${sym}</a></td>
                    <td class="muted"><c:out value="${q.name}"/></td>
                    <td class="num price"><fmt:formatNumber value="${q.last}" pattern="#,##0.00"/></td>
                    <td class="num chgp ${q.changePercent >= 0 ? 'up' : 'down'}">${q.changePercent >= 0 ? '+' : ''}<fmt:formatNumber value="${q.changePercent}" pattern="0.00"/>%</td>
                    <td class="num vol"><fmt:formatNumber value="${q.volume}" pattern="#,##0"/></td>
                    <td class="num">
                      <a class="btn btn-ghost sm" href="${pageContext.request.contextPath}/trade?symbol=${sym}">Trade</a>
                      <form method="post" action="${pageContext.request.contextPath}/watchlist/remove" class="inline-form">
                        <input type="hidden" name="csrf" value="${csrf}">
                        <input type="hidden" name="symbol" value="${sym}">
                        <button class="btn btn-ghost sm" type="submit">Remove</button>
                      </form>
                    </td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </div>
        </c:otherwise>
      </c:choose>
      <form method="post" action="${pageContext.request.contextPath}/watchlist/add" class="inline-form add-row">
        <input type="hidden" name="csrf" value="${csrf}">
        <select name="symbol" class="input">
          <c:forEach items="${quotes}" var="q">
            <option value="${q.symbol}">${q.symbol} — <c:out value="${q.name}"/></option>
          </c:forEach>
        </select>
        <button class="btn btn-primary" type="submit">+ Add to Watchlist</button>
      </form>
    </div>

    <div class="card">
      <div class="card-head"><h2>Price Alerts</h2></div>
      <c:choose>
        <c:when test="${empty alerts}">
          <p class="empty">No price alerts configured yet.</p>
        </c:when>
        <c:otherwise>
          <div class="table-wrap">
            <table class="table">
              <thead><tr><th>Symbol</th><th>Condition</th><th class="num">Threshold (₹)</th><th>Status</th><th>Created</th><th></th></tr></thead>
              <tbody>
                <c:forEach items="${alerts}" var="a">
                  <tr>
                    <td class="sym"><a href="${pageContext.request.contextPath}/stock/${a.SYMBOL}">${a.SYMBOL}</a></td>
                    <td>${a.DIRECTION == 'ABOVE' ? 'Crosses ABOVE' : 'Falls BELOW'}</td>
                    <td class="num">₹<fmt:formatNumber value="${a.THRESHOLD}" pattern="#,##0.00"/></td>
                    <td><span class="badge ${a.STATUS == 'ACTIVE' ? 'badge-open' : a.STATUS == 'TRIGGERED' ? 'badge-up' : 'badge-neutral'}">${a.STATUS}</span></td>
                    <td class="muted small">${a.CREATED_AT}</td>
                    <td class="num">
                      <c:if test="${a.STATUS == 'ACTIVE'}">
                        <form method="post" action="${pageContext.request.contextPath}/alerts/cancel" class="inline-form">
                          <input type="hidden" name="csrf" value="${csrf}">
                          <input type="hidden" name="alertId" value="${a.ID}">
                          <button class="btn btn-ghost sm" type="submit">Cancel</button>
                        </form>
                      </c:if>
                    </td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </div>
        </c:otherwise>
      </c:choose>
      <form method="post" action="${pageContext.request.contextPath}/alerts" class="inline-form add-row">
        <input type="hidden" name="csrf" value="${csrf}">
        <select name="symbol" class="input">
          <c:forEach items="${quotes}" var="q">
            <option value="${q.symbol}">${q.symbol} (₹<fmt:formatNumber value="${q.last}" pattern="#,##0.00"/>)</option>
          </c:forEach>
        </select>
        <select name="direction" class="input">
          <option value="ABOVE">Crosses ABOVE</option>
          <option value="BELOW">Falls BELOW</option>
        </select>
        <input type="number" step="0.05" min="0.05" name="threshold" class="input" placeholder="Trigger price (₹)" required>
        <button class="btn btn-primary" type="submit">Set Alert</button>
      </form>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
  <script>window.TS_CTX='${pageContext.request.contextPath}';</script>
  <script src="${pageContext.request.contextPath}/js/app.js" defer></script>
  <script>
    (function boot(){ if (window.TS && window.TS.init) { TS.init('watchlist'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
