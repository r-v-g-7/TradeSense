<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ attribute name="active" required="false" rtexprvalue="true" %>
<%@ attribute name="fullname" required="false" rtexprvalue="true" %>
<nav class="topnav">
  <div class="nav-inner">
    <a class="brand" href="${pageContext.request.contextPath}/dashboard">
      <span class="logo-mark">TS</span> TradeSense
    </a>
    <button type="button" class="nav-toggle" aria-label="Toggle navigation" onclick="document.querySelector('.topnav').classList.toggle('nav-open')">&#9776;</button>
    <div class="nav-links">
      <a href="${pageContext.request.contextPath}/dashboard"
         class="${active == 'dashboard' ? 'active' : ''}">Dashboard</a>
      <a href="${pageContext.request.contextPath}/market"
         class="${active == 'market' ? 'active' : ''}">Market</a>
      <a href="${pageContext.request.contextPath}/trade"
         class="${active == 'trade' ? 'active' : ''}">Trade</a>
      <a href="${pageContext.request.contextPath}/portfolio"
         class="${active == 'portfolio' ? 'active' : ''}">Portfolio</a>
      <a href="${pageContext.request.contextPath}/orders"
         class="${active == 'orders' ? 'active' : ''}">Orders</a>
      <a href="${pageContext.request.contextPath}/trades"
         class="${active == 'trades' ? 'active' : ''}">Trades</a>
      <a href="${pageContext.request.contextPath}/watchlist"
         class="${active == 'watchlist' ? 'active' : ''}">Watchlist</a>
      <a href="${pageContext.request.contextPath}/notifications"
         class="${active == 'notifications' ? 'active' : ''}">Alerts</a>
      <c:if test="${sessionScope.role == 'ADMIN'}">
        <a href="${pageContext.request.contextPath}/admin"
           class="${active == 'admin' ? 'active' : ''}">Admin</a>
      </c:if>
    </div>
    <div class="nav-right">
      <a href="${pageContext.request.contextPath}/notifications" class="nav-bell" title="Notifications">&#128276;<c:if test="${unread > 0}"><span class="bell-count">${unread}</span></c:if></a>
      <span class="nav-user"><c:out value="${empty fullname ? sessionScope.username : fullname}"/></span>
      <form method="post" action="${pageContext.request.contextPath}/logout" class="inline-form">
        <input type="hidden" name="csrf" value="${csrf}">
        <button type="submit" class="btn btn-ghost sm">Sign out</button>
      </form>
    </div>
  </div>
</nav>
