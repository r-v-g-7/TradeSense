<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="page" content="login">
  <title>Sign in · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body class="auth-body">
  <div class="auth-card">
    <div class="auth-brand">
      <span class="logo-mark lg">TS</span>
      <h1>TradeSense</h1>
      <p class="muted">Real-Time NSE Paper Trading &amp; Analytics</p>
    </div>
    <c:if test="${not empty error}">
      <div class="alert alert-error"><c:out value="${error}"/></div>
    </c:if>
    <c:if test="${not empty success}">
      <div class="alert alert-success"><c:out value="${success}"/></div>
    </c:if>
    <form method="post" action="${pageContext.request.contextPath}/login">
      <input type="hidden" name="csrf" value="${csrf}">
      <c:if test="${not empty next}">
        <input type="hidden" name="next" value="<c:out value='${next}'/>">
      </c:if>
      <label>Username
        <input type="text" name="username" class="input" required autofocus autocomplete="username" placeholder="e.g. demo">
      </label>
      <label>Password
        <input type="password" name="password" class="input" required autocomplete="current-password" placeholder="Enter password">
      </label>
      <button type="submit" class="btn btn-primary btn-block">Sign in</button>
    </form>
    <p class="auth-alt">No account? <a href="${pageContext.request.contextPath}/register">Create one</a></p>
    <div class="demo-creds">
      <p>Demo accounts (₹10,00,000 paper capital):</p>
      <p><code>demo / demo123</code> (Trader) &nbsp;&middot;&nbsp; <code>admin / admin123</code> (Admin)</p>
    </div>
  </div>
</body>
</html>
