<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Admin Console · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="admin" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Administrator Console</h1>
        <p class="muted">Market engine controls, platform metrics, trader accounts, and immutable audit trail</p>
      </div>
      <div class="btn-row">
        <span class="badge badge-feed">${feedLabel}</span>
        <a href="${pageContext.request.contextPath}/admin/leaderboard" class="btn btn-primary sm">Trader Leaderboard</a>
      </div>
    </div>

    <c:if test="${not empty success}">
      <div class="alert alert-success"><c:out value="${success}"/></div>
    </c:if>

    <div class="grid stats-grid">
      <div class="card stat-card">
        <span class="muted small">Market Engine</span>
        <div class="big-num ${engineRunning ? 'up' : 'down'}">${engineRunning ? 'RUNNING' : 'PAUSED'}</div>
        <form method="post" action="${pageContext.request.contextPath}/admin/engine" class="inline-form">
          <input type="hidden" name="csrf" value="${csrf}">
          <input type="hidden" name="action" value="${engineRunning ? 'pause' : 'start'}">
          <button class="btn btn-ghost sm" type="submit">${engineRunning ? 'Pause Engine' : 'Resume Engine'}</button>
        </form>
      </div>
      <div class="card stat-card">
        <span class="muted small">Volatility Regime</span>
        <div class="big-num small-num">${volMode}</div>
        <div class="btn-row">
          <form method="post" action="${pageContext.request.contextPath}/admin/engine" class="inline-form">
            <input type="hidden" name="csrf" value="${csrf}">
            <input type="hidden" name="action" value="calm">
            <button class="btn ${volMode == 'CALM' ? 'btn-primary' : 'btn-ghost'} sm" type="submit">Calm</button>
          </form>
          <form method="post" action="${pageContext.request.contextPath}/admin/engine" class="inline-form">
            <input type="hidden" name="csrf" value="${csrf}">
            <input type="hidden" name="action" value="normal">
            <button class="btn ${volMode == 'NORMAL' ? 'btn-primary' : 'btn-ghost'} sm" type="submit">Normal</button>
          </form>
          <form method="post" action="${pageContext.request.contextPath}/admin/engine" class="inline-form">
            <input type="hidden" name="csrf" value="${csrf}">
            <input type="hidden" name="action" value="wild">
            <button class="btn ${volMode == 'WILD' ? 'btn-primary' : 'btn-ghost'} sm" type="submit">Wild</button>
          </form>
        </div>
      </div>
      <div class="card stat-card">
        <span class="muted small">Macro Regime &amp; News</span>
        <div class="big-num small-num">${regime} <span class="muted small">(${regimeDrift}%/yr)</span></div>
        <form method="post" action="${pageContext.request.contextPath}/admin/engine" class="inline-form">
          <input type="hidden" name="csrf" value="${csrf}">
          <input type="hidden" name="action" value="news">
          <button class="btn btn-ghost sm" type="submit">Fire News Shock</button>
        </form>
      </div>
      <div class="card stat-card">
        <span class="muted small">Exchange Activity</span>
        <div class="big-num small-num">${totalTrades} fills / ${totalOrders} orders</div>
        <span class="muted small">${stockCount} NSE stocks &middot; ${openOrders} open &middot; ₹<fmt:formatNumber value="${totalTurnover}" pattern="#,##0"/> turnover</span>
      </div>
    </div>

    <div class="grid two-col">
      <div class="card">
        <div class="card-head"><h2>Registered Accounts (${users.size()})</h2></div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>User</th><th>Role</th><th class="num">Cash Balance</th><th>Last Login</th></tr></thead>
            <tbody>
              <c:forEach items="${users}" var="u">
                <tr>
                  <td><strong><c:out value="${u.username}"/></strong><span class="muted small"> &middot; <c:out value="${u.fullName}"/></span></td>
                  <td><span class="badge ${u.role == 'ADMIN' ? 'badge-open' : 'badge-neutral'}">${u.role}</span></td>
                  <td class="num">₹<fmt:formatNumber value="${u.cashBalance}" pattern="#,##0.00"/></td>
                  <td class="muted small">${u.lastLoginAt}</td>
                </tr>
              </c:forEach>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h2>Audit Log (Latest 50)</h2></div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>Timestamp</th><th>User</th><th>Action</th><th>Detail</th></tr></thead>
            <tbody>
              <c:forEach items="${audit}" var="a">
                <tr>
                  <td class="muted small">${a.AT}</td>
                  <td class="num">${empty a.USER_ID ? 'SYS' : a.USER_ID}</td>
                  <td><span class="badge badge-neutral">${a.ACTION}</span></td>
                  <td class="small"><c:out value="${a.DETAIL}"/></td>
                </tr>
              </c:forEach>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java (Servlets · JSP · JDBC · Spring 6)</span>
    <span class="muted">Real NSE data with simulation fallback. Paper money only.</span>
  </footer>
</body>
</html>
