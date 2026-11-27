<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Trader Leaderboard · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="admin" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Trader Leaderboard</h1>
        <p class="muted">Ranked by total marked-to-market equity (Cash + Open Holdings)</p>
      </div>
      <a href="${pageContext.request.contextPath}/admin" class="btn btn-ghost sm">&larr; Back to Admin Console</a>
    </div>

    <div class="card">
      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr><th>Rank</th><th>Trader</th><th>Role</th><th class="num">Open Pos</th><th class="num">Fills</th><th class="num">Cash (₹)</th><th class="num">Holdings (₹)</th><th class="num">Total Equity (₹)</th><th class="num">Return %</th></tr>
          </thead>
          <tbody>
            <c:forEach items="${rows}" var="r" varStatus="st">
              <tr>
                <td class="num"><strong>#${st.index + 1}</strong></td>
                <td><strong><c:out value="${r.username}"/></strong> <span class="muted small">&middot; <c:out value="${r.fullName}"/></span></td>
                <td><span class="badge ${r.role == 'ADMIN' ? 'badge-open' : 'badge-neutral'}">${r.role}</span></td>
                <td class="num">${r.openPositions}</td>
                <td class="num">${r.trades}</td>
                <td class="num">₹<fmt:formatNumber value="${r.cash}" pattern="#,##0.00"/></td>
                <td class="num">₹<fmt:formatNumber value="${r.marketValue}" pattern="#,##0.00"/></td>
                <td class="num"><strong>₹<fmt:formatNumber value="${r.equity}" pattern="#,##0.00"/></strong></td>
                <td class="num ${r.returnPct >= 0 ? 'up' : 'down'}">${r.returnPct >= 0 ? '+' : ''}<fmt:formatNumber value="${r.returnPct}" pattern="0.00"/>%</td>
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
</body>
</html>
