<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Orders · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="orders" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Order Book</h1>
        <p class="muted">Open orders are evaluated against live prices on every engine tick</p>
      </div>
      <div class="btn-row">
        <a href="${pageContext.request.contextPath}/trade" class="btn btn-primary sm">+ Place Order</a>
        <a href="${pageContext.request.contextPath}/trades" class="btn btn-ghost sm">Trade History</a>
      </div>
    </div>

    <c:if test="${not empty error}">
      <div class="alert alert-error"><c:out value="${error}"/></div>
    </c:if>
    <c:if test="${not empty success}">
      <div class="alert alert-success"><c:out value="${success}"/></div>
    </c:if>

    <div class="card">
      <div class="card-head"><h2>Open Orders</h2></div>
      <c:choose>
        <c:when test="${empty openOrders}">
          <p class="empty">No active open orders. Market orders fill automatically on the next tick (~1.5s).</p>
        </c:when>
        <c:otherwise>
          <div class="table-wrap">
            <table class="table">
              <thead>
                <tr><th>#</th><th>Placed</th><th>Symbol</th><th>Side</th><th>Type</th><th class="num">Qty</th><th class="num">Filled</th><th class="num">Limit</th><th class="num">Stop</th><th>TIF</th><th>Status</th><th></th></tr>
              </thead>
              <tbody>
                <c:forEach items="${openOrders}" var="o">
                  <tr>
                    <td class="num">${o.id}</td>
                    <td class="muted small">${o.placedAt}</td>
                    <td class="sym"><a href="${pageContext.request.contextPath}/stock/${o.symbol}">${o.symbol}</a></td>
                    <td><span class="badge ${o.side == 'BUY' ? 'badge-up' : 'badge-down'}">${o.side}</span></td>
                    <td>${o.type}</td>
                    <td class="num">${o.quantity}</td>
                    <td class="num">${o.filledQty}</td>
                    <td class="num"><c:choose><c:when test="${o.limitPrice > 0}">₹<fmt:formatNumber value="${o.limitPrice}" pattern="#,##0.00"/></c:when><c:otherwise>—</c:otherwise></c:choose></td>
                    <td class="num"><c:choose><c:when test="${o.stopPrice > 0}">₹<fmt:formatNumber value="${o.stopPrice}" pattern="#,##0.00"/></c:when><c:otherwise>—</c:otherwise></c:choose></td>
                    <td>${o.tif}</td>
                    <td><span class="badge badge-open">${o.status}</span></td>
                    <td class="num">
                      <form method="post" action="${pageContext.request.contextPath}/orders/cancel" class="inline-form">
                        <input type="hidden" name="csrf" value="${csrf}">
                        <input type="hidden" name="orderId" value="${o.id}">
                        <button class="btn btn-ghost sm" type="submit">Cancel</button>
                      </form>
                    </td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </div>
        </c:otherwise>
      </c:choose>
    </div>

    <div class="card">
      <div class="card-head"><h2>Order History (Latest 50)</h2></div>
      <c:choose>
        <c:when test="${empty history}">
          <p class="empty">No orders placed yet.</p>
        </c:when>
        <c:otherwise>
          <div class="table-wrap">
            <table class="table">
              <thead><tr><th>#</th><th>Placed</th><th>Symbol</th><th>Side</th><th>Type</th><th class="num">Qty</th><th class="num">Filled</th><th>TIF</th><th>Status</th></tr></thead>
              <tbody>
                <c:forEach items="${history}" var="o">
                  <tr>
                    <td class="num">${o.id}</td>
                    <td class="muted small">${o.placedAt}</td>
                    <td class="sym"><a href="${pageContext.request.contextPath}/stock/${o.symbol}">${o.symbol}</a></td>
                    <td><span class="badge ${o.side == 'BUY' ? 'badge-up' : 'badge-down'}">${o.side}</span></td>
                    <td>${o.type}</td>
                    <td class="num">${o.quantity}</td>
                    <td class="num">${o.filledQty}</td>
                    <td>${o.tif}</td>
                    <td><span class="badge ${o.status == 'FILLED' ? 'badge-up' : o.status == 'REJECTED' ? 'badge-down' : o.status == 'CANCELLED' || o.status == 'EXPIRED' ? 'badge-neutral' : 'badge-open'}">${o.status}</span></td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </div>
        </c:otherwise>
      </c:choose>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
  <script>window.TS_CTX='${pageContext.request.contextPath}';</script>
  <script src="${pageContext.request.contextPath}/js/app.js" defer></script>
  <script>
    (function boot(){ if (window.TS && window.TS.init) { TS.init('orders'); } else { setTimeout(boot, 30); } })();
  </script>
</body>
</html>
