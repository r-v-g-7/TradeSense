package com.tradesense.web;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;

/**
 * Security and session-based authentication filter.
 *
 * 1. Enforces UTF-8 request/response encoding.
 * 2. Maintains a per-session synchronizer CSRF token and validates it on
 *    every state-changing POST request (returning HTTP 403 on mismatch).
 * 3. Protects all non-public routes behind an authenticated session and
 *    restricts /admin/** to the ADMIN role (returning HTTP 403 otherwise).
 */
public class AuthFilter implements Filter {

    public static final String CSRF_SESSION_ATTR = "csrfToken";
    public static final String CSRF_REQUEST_ATTR = "csrf";

    private static final SecureRandom RNG = new SecureRandom();

    private static final String[] STATIC_PREFIXES = {
            "/css/", "/js/", "/img/", "/favicon"
    };

    private static final String[] PUBLIC = {
            "/login", "/register", "/stream/", "/api/public/", "/error"
    };

    public static String ensureCsrfToken(HttpSession session) {
        String token = (String) session.getAttribute(CSRF_SESSION_ATTR);
        if (token == null || token.isEmpty()) {
            byte[] bytes = new byte[24];
            RNG.nextBytes(bytes);
            token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
            session.setAttribute(CSRF_SESSION_ATTR, token);
        }
        return token;
    }

    @Override
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest request = (HttpServletRequest) req;
        HttpServletResponse response = (HttpServletResponse) res;
        request.setCharacterEncoding("UTF-8");
        response.setCharacterEncoding("UTF-8");

        String path = request.getRequestURI().substring(request.getContextPath().length());

        // Static assets skip session/CSRF work
        for (String p : STATIC_PREFIXES) {
            if (path.startsWith(p)) {
                chain.doFilter(req, res);
                return;
            }
        }

        // Security headers
        response.setHeader("X-Content-Type-Options", "nosniff");
        response.setHeader("X-Frame-Options", "SAMEORIGIN");

        // SSE stream is GET-only and long-lived; don't force new session creation
        if (path.startsWith("/stream/")) {
            chain.doFilter(req, res);
            return;
        }

        // Ensure CSRF token for all HTML/form requests
        HttpSession session = request.getSession(true);
        String token = ensureCsrfToken(session);
        request.setAttribute(CSRF_REQUEST_ATTR, token);

        if ("POST".equalsIgnoreCase(request.getMethod())) {
            String supplied = request.getParameter("csrf");
            if (supplied == null) {
                supplied = request.getHeader("X-CSRF-Token");
            }
            if (supplied == null || !token.equals(supplied)) {
                response.sendError(HttpServletResponse.SC_FORBIDDEN,
                        "Invalid or missing form security token. Please reload the page.");
                return;
            }
        }

        boolean publicPath = path.equals("/") || path.isEmpty();
        if (!publicPath) {
            for (String p : PUBLIC) {
                if (path.startsWith(p)) {
                    publicPath = true;
                    break;
                }
            }
        }

        if (publicPath) {
            chain.doFilter(req, res);
            return;
        }

        boolean loggedIn = session.getAttribute("userId") != null;
        if (!loggedIn) {
            String target = path;
            String qs = request.getQueryString();
            if (qs != null && !qs.isEmpty()) target += "?" + qs;
            String encoded = URLEncoder.encode(target, StandardCharsets.UTF_8);
            response.sendRedirect(request.getContextPath() + "/login?next=" + encoded);
            return;
        }

        if (path.startsWith("/admin")) {
            String role = (String) session.getAttribute("role");
            if (!"ADMIN".equals(role)) {
                response.sendError(HttpServletResponse.SC_FORBIDDEN, "Admin access required");
                return;
            }
        }

        chain.doFilter(req, res);
    }
}
