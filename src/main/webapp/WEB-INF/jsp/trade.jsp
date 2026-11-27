<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Trade · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="trade" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Order Ticket</h1>
        <p class="muted">Market, Limit, Stop, Stop-Limit and Trailing Stop orders &middot; DAY or GTC</p>
      </div>
      <div class="index-box">
        <span class="muted small">AVAILABLE CASH</span><br>
        <span class="index-value">₹<fmt:formatNumber value="${cashBalance}" pattern="#,##0.00"/></span>
      </div>
    </div>

    <c:if test="${not empty error}">
      <div class="alert alert-error"><c:out value="${error}"/></div>
    </c:if>
    <c:if test="${not empty success}">
      <div class="alert alert-success"><c:out value="${success}"/></div>
    </c:if>

    <div class="grid two-col">
      <div class="card">
        <form method="post" action="${pageContext.request.contextPath}/orders" id="order-form">
          <input type="hidden" name="csrf" value="${csrf}">
          <label>Symbol
            <select name="symbol" id="symbol" class="input" required>
              <c:forEach items="${quotes}" var="q">
                <option value="${q.symbol}"
                        data-name="<c:out value='${q.name}'/>"
                        data-sector="${q.sector}"
                        data-last="${q.last}"
                        data-chgp="${q.changePercent}"
                        data-high="${q.high}"
                        data-low="${q.low}"
                        data-vol="${q.volume}"
                        data-held="${empty holdingsMap[q.symbol] ? 0 : holdingsMap[q.symbol]}"
                        ${q.symbol == preselect ? 'selected' : ''}>
                  ${q.symbol} — <c:out value="${q.name}"/> (₹<fmt:formatNumber value="${q.last}" pattern="#,##0.00"/>)
                </option>
              </c:forEach>
            </select>
          </label>
          <div class="side-toggle">
            <label class="side-btn"><input type="radio" name="side" value="BUY" ${preselectSide != 'SELL' ? 'checked' : ''}> BUY</label>
            <label class="side-btn sell"><input type="radio" name="side" value="SELL" ${preselectSide == 'SELL' ? 'checked' : ''}> SELL</label>
          </div>
          <div class="grid two-even">
            <label>Order type
              <select name="type" id="type" class="input" onchange="TS.orderTypeChanged()">
                <option value="MARKET">Market</option>
                <option value="LIMIT">Limit</option>
                <option value="STOP">Stop</option>
                <option value="STOP_LIMIT">Stop-Limit</option>
                <option value="TRAILING_STOP">Trailing Stop</option>
              </select>
            </label>
            <label>Time in force
              <select name="tif" class="input">
                <option value="DAY">DAY (24h expiry)</option>
                <option value="GTC">GTC (Good Till Cancelled)</option>
              </select>
            </label>
          </div>
          <label>Quantity (shares)
            <input type="number" name="qty" id="qty" class="input" min="1" max="100000" value="10" required>
          </label>
          <div id="limit-row" class="hidden">
            <label>Limit price (₹)
              <input type="number" step="0.05" min="0.05" name="limitPrice" id="limitPrice" class="input" placeholder="0.00">
            </label>
          </div>
          <div id="stop-row" class="hidden">
            <label>Stop trigger price (₹)
              <input type="number" step="0.05" min="0.05" name="stopPrice" id="stopPrice" class="input" placeholder="0.00">
            </label>
          </div>
          <div id="trail-row" class="hidden">
            <label>Trail percentage (% from extreme)
              <input type="number" step="0.1" min="0.1" max="50" name="trailPercent" id="trailPercent" class="input" placeholder="e.g. 2.5">
            </label>
          </div>
          <div class="est-box" id="est-box">Estimated order value: —</div>
          <button type="submit" class="btn btn-primary btn-block">Submit Order</button>
        </form>
      </div>

      <div>
        <div class="card">
          <div class="card-head"><h2>Live Quick Quote</h2><span class="live-dot"></span></div>
          <table class="table kv-table" id="quick-quote">
            <tr><td>Symbol</td><td class="num" id="qq-sym">—</td></tr>
            <tr><td>Last Price</td><td class="num" id="qq-last">—</td></tr>
            <tr><td>Day Change</td><td class="num" id="qq-chg">—</td></tr>
            <tr><td>Day Range</td><td class="num" id="qq-range">—</td></tr>
            <tr><td>Volume</td><td class="num" id="qq-vol">—</td></tr>
            <tr><td>Your Holdings</td><td class="num" id="qq-held">0 shares</td></tr>
          </table>
          <p class="muted small pad">Orders match server-side on every engine tick (~1.5s). Market &amp; Stop orders model 0.08% slippage; commission is 0.05% (min ₹5.00).</p>
        </div>

        <c:if test="${not empty openOrders}">
          <div class="card">
            <div class="card-head">
              <h2>Your Open Orders</h2>
              <a href="${pageContext.request.contextPath}/orders" class="link ml-auto">Manage all &rarr;</a>
            </div>
            <table class="table">
              <thead><tr><th>#</th><th>Symbol</th><th>Side</th><th>Type</th><th class="num">Qty</th></tr></thead>
              <tbody>
                <c:forEach items="${openOrders}" var="o">
                  <tr>
                    <td class="num">${o.id}</td>
                    <td class="sym">${o.symbol}</td>
                    <td><span class="badge ${o.side == 'BUY' ? 'badge-up' : 'badge-down'}">${o.side}</span></td>
                    <td>${o.type}</td>
                    <td class="num">${o.quantity}</td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </div>
        </c:if>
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
    (function boot(){ if (window.TS && window.TS.init) { TS.init('trade'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
