<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Trade History · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="trades" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Trade Executions</h1>
        <p class="muted">Every fill produced by the server-side matching engine</p>
      </div>
      <div class="btn-row">
        <a href="${pageContext.request.contextPath}/orders" class="btn btn-ghost sm">Order Book</a>
        <a href="${pageContext.request.contextPath}/portfolio/export" class="btn btn-primary sm">Export CSV</a>
      </div>
    </div>
    <div class="card">
      <c:choose>
        <c:when test="${empty trades}">
          <p class="empty">No fills yet. Place a trade and executions will appear here immediately.</p>
        </c:when>
        <c:otherwise>
          <div class="table-wrap">
            <table class="table">
              <thead><tr><th>Trade #</th><th>Order #</th><th>Executed At</th><th>Symbol</th><th>Side</th><th class="num">Qty</th><th class="num">Fill Price</th><th class="num">Gross Value</th><th class="num">Commission</th></tr></thead>
              <tbody>
                <c:forEach items="${trades}" var="t">
                  <tr>
                    <td class="num muted">${t.id}</td>
                    <td class="num muted">#${t.orderId}</td>
                    <td class="muted small">${t.executedAt}</td>
                    <td class="sym"><a href="${pageContext.request.contextPath}/stock/${t.symbol}">${t.symbol}</a></td>
                    <td><span class="badge ${t.side == 'BUY' ? 'badge-up' : 'badge-down'}">${t.side}</span></td>
                    <td class="num">${t.quantity}</td>
                    <td class="num">₹<fmt:formatNumber value="${t.price}" pattern="#,##0.00"/></td>
                    <td class="num">₹<fmt:formatNumber value="${t.grossValue}" pattern="#,##0.00"/></td>
                    <td class="num muted">₹<fmt:formatNumber value="${t.commission}" pattern="#,##0.00"/></td>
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
</body>
</html>
