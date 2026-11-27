<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Notifications · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body>
  <ts:navbar active="notifications" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <div class="page-head">
      <div>
        <h1>Notification Center</h1>
        <p class="muted">Order fills, triggered price alerts, and platform events &middot; ${unread} unread marked read</p>
      </div>
    </div>
    <div class="card">
      <c:choose>
        <c:when test="${empty notifs}">
          <p class="empty">No notifications yet. Place an order or set a price alert and engine events will appear here.</p>
        </c:when>
        <c:otherwise>
          <div class="notif-list">
            <c:forEach items="${notifs}" var="n">
              <div class="notif-row ${n.READ ? '' : 'notif-unread'}">
                <span class="badge ${n.KIND == 'ORDER' ? 'badge-up' : n.KIND == 'ALERT' ? 'badge-open' : 'badge-neutral'}">${n.KIND}</span>
                <div class="notif-body">
                  <div><c:out value="${n.MESSAGE}"/></div>
                  <div class="muted small">${n.CREATED_AT}</div>
                </div>
              </div>
            </c:forEach>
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
