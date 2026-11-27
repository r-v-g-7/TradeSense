<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="ts" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${empty title ? 'TradeSense' : title} · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📈</text></svg>">
</head>
<body>
  <ts:navbar active="${param.active}" fullname="${sessionScope.fullName}"/>
  <main class="container">
    <c:if test="${not empty error}">
      <div class="alert alert-error">${error}</div>
    </c:if>
    <c:if test="${not empty success}">
      <div class="alert alert-success">${success}</div>
    </c:if>
    ${body}
  </main>
  <footer class="footer">
    <span>TradeSense · Advanced Java Project · Servlets · JSP · JDBC · Spring</span>
    <span class="muted">Simulated market. Paper money only. Not investment advice.</span>
  </footer>
  <script src="${pageContext.request.contextPath}/js/app.js"></script>
</body>
</html>
