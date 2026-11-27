<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Create account · TradeSense</title>
  <link rel="stylesheet" href="${pageContext.request.contextPath}/css/app.css">
</head>
<body class="auth-body">
  <div class="auth-card">
    <div class="auth-brand">
      <span class="logo-mark lg">TS</span>
      <h1>Create your desk</h1>
      <p class="muted">Start with ₹10,00,000 paper capital on 20 NSE blue-chips</p>
    </div>
    <c:if test="${not empty errors}">
      <div class="alert alert-error">
        <ul class="err-list">
          <c:forEach items="${errors}" var="e">
            <li><c:out value="${e}"/></li>
          </c:forEach>
        </ul>
      </div>
    </c:if>
    <c:if test="${empty errors and not empty error}">
      <div class="alert alert-error"><c:out value="${error}"/></div>
    </c:if>
    <form method="post" action="${pageContext.request.contextPath}/register">
      <input type="hidden" name="csrf" value="${csrf}">
      <label>Full name
        <input type="text" name="fullName" class="input" required minlength="3" placeholder="e.g. Aarav Sharma">
      </label>
      <label>Username
        <input type="text" name="username" class="input" required minlength="3" maxlength="32" placeholder="e.g. aarav_trader">
      </label>
      <label>Email
        <input type="email" name="email" class="input" required placeholder="aarav@example.com">
      </label>
      <label>Password
        <input type="password" name="password" class="input" required minlength="6" placeholder="At least 6 characters">
      </label>
      <button type="submit" class="btn btn-primary btn-block">Create account</button>
    </form>
    <p class="auth-alt">Already have an account? <a href="${pageContext.request.contextPath}/login">Sign in</a></p>
  </div>
</body>
</html>
