package com.tradesense.web.controller;

import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.web.AuthFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Registration, login, and logout controller.
 * Uses PBKDF2-HMAC-SHA256 password hashing (210,000 iterations, per-user salt),
 * session-ID rotation on authentication to prevent session fixation, and
 * application-relative redirect validation to prevent open redirects.
 */
@Controller
public class AuthController {

    private static final Pattern EMAIL_RE = Pattern.compile("^[A-Za-z0-9._%+\\-]+@[A-Za-z0-9.\\-]+\\.[A-Za-z]{2,}$");
    private static final Pattern USERNAME_RE = Pattern.compile("^[A-Za-z0-9_.-]{3,32}$");

    private final UserDao userDao;
    private final MiscDao miscDao;

    public AuthController(UserDao userDao, MiscDao miscDao) {
        this.userDao = userDao;
        this.miscDao = miscDao;
    }

    @GetMapping("/")
    public String root(HttpSession session) {
        if (session != null && session.getAttribute("userId") != null) {
            return "redirect:/dashboard";
        }
        return "redirect:/login";
    }

    @GetMapping("/login")
    public String loginPage(@RequestParam(required = false) String next,
                            HttpSession session, Model model) {
        if (session != null && session.getAttribute("userId") != null) {
            return "redirect:/dashboard";
        }
        if (isSafeNext(next)) {
            model.addAttribute("next", next);
        }
        return "login";
    }

    @PostMapping("/login")
    public String doLogin(@RequestParam String username,
                          @RequestParam String password,
                          @RequestParam(required = false) String next,
                          HttpServletRequest request,
                          Model model) {
        try {
            UserDao.UserRow u = username == null ? null : userDao.findByUsername(username.trim());
            if (u == null || !PasswordHasher.verify(password, u.passwordHash)) {
                model.addAttribute("error", "Invalid username or password");
                if (isSafeNext(next)) model.addAttribute("next", next);
                return "login";
            }
            request.changeSessionId(); // prevents session fixation
            HttpSession session = request.getSession(true);
            AuthFilter.ensureCsrfToken(session);
            session.setAttribute("userId", u.id);
            session.setAttribute("username", u.username);
            session.setAttribute("fullName", u.fullName);
            session.setAttribute("role", u.role);
            userDao.updateLastLogin(u.id);
            miscDao.audit(u.id, "LOGIN", "user " + u.username + " logged in");
            return isSafeNext(next) ? "redirect:" + next : "redirect:/dashboard";
        } catch (Exception e) {
            model.addAttribute("error", "Login failed: " + e.getMessage());
            return "login";
        }
    }

    @GetMapping("/register")
    public String registerPage() {
        return "register";
    }

    @PostMapping("/register")
    public String doRegister(@RequestParam String username,
                             @RequestParam String password,
                             @RequestParam String fullName,
                             @RequestParam String email,
                             RedirectAttributes ra,
                             Model model) {
        List<String> errors = new ArrayList<>();
        String uname = username == null ? "" : username.trim();
        String fname = fullName == null ? "" : fullName.trim();
        String mail = email == null ? "" : email.trim().toLowerCase();

        if (fname.length() < 3) {
            errors.add("Full name must be at least 3 characters.");
        }
        if (!USERNAME_RE.matcher(uname).matches()) {
            errors.add("Username must be 3-32 characters (letters, digits, _, ., -).");
        }
        if (!EMAIL_RE.matcher(mail).matches()) {
            errors.add("Enter a valid email address.");
        }
        if (password == null || password.length() < 6) {
            errors.add("Password must be at least 6 characters.");
        }

        if (!errors.isEmpty()) {
            model.addAttribute("errors", errors);
            model.addAttribute("error", String.join(" ", errors));
            return "register";
        }

        try {
            if (userDao.findByUsername(uname) != null) {
                model.addAttribute("error", "Username already taken.");
                return "register";
            }
            if (userDao.findByEmail(mail) != null) {
                model.addAttribute("error", "An account with this email already exists.");
                return "register";
            }
            UserDao.UserRow u = new UserDao.UserRow();
            u.username = uname;
            u.passwordHash = PasswordHasher.hash(password);
            u.fullName = fname;
            u.email = mail;
            u.role = "TRADER";
            u.cashBalance = 1_000_000;
            userDao.insert(u);
            miscDao.audit(null, "REGISTER", "new user " + u.username);
            ra.addFlashAttribute("success", "Account created with Rs 10,00,000 paper capital. Please sign in.");
            return "redirect:/login";
        } catch (Exception e) {
            model.addAttribute("error", "Registration failed: " + e.getMessage());
            return "register";
        }
    }

    @PostMapping("/logout")
    public String logoutPost(HttpSession session) {
        return performLogout(session);
    }

    @GetMapping("/logout")
    public String logoutGet(HttpSession session) {
        return performLogout(session);
    }

    private String performLogout(HttpSession session) {
        if (session != null) {
            try {
                miscDao.audit((Long) session.getAttribute("userId"), "LOGOUT",
                        (String) session.getAttribute("username"));
            } catch (Exception ignored) {
            }
            session.invalidate();
        }
        return "redirect:/login";
    }

    private static boolean isSafeNext(String next) {
        return next != null && next.startsWith("/") && !next.startsWith("//") && !next.contains("\r") && !next.contains("\n");
    }
}
