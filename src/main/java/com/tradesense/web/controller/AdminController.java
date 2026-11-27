package com.tradesense.web.controller;

import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.OrderDao;
import com.tradesense.dao.spring.PositionDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.market.MarketEngine;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Admin console: engine controls, platform statistics, trader leaderboard, users, and audit log. */
@Controller
public class AdminController {

    private final MarketEngine engine;
    private final UserDao userDao;
    private final MiscDao miscDao;
    private final PositionDao positionDao;
    private final OrderDao orderDao;
    private final TradeDao tradeDao;

    public AdminController(MarketEngine engine, UserDao userDao, MiscDao miscDao,
                           PositionDao positionDao, OrderDao orderDao, TradeDao tradeDao) {
        this.engine = engine;
        this.userDao = userDao;
        this.miscDao = miscDao;
        this.positionDao = positionDao;
        this.orderDao = orderDao;
        this.tradeDao = tradeDao;
    }

    @GetMapping("/admin")
    public String adminHome(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) model.addAttribute("unread", miscDao.unreadCount(uid));
        model.addAttribute("title", "Admin Console");
        model.addAttribute("engineRunning", engine.isRunning());
        model.addAttribute("volMode", engine.getVolatilityMode().name());
        model.addAttribute("regime", engine.getRegime().name());
        model.addAttribute("regimeDrift", Math.round(engine.getRegimeDrift() * 1000.0) / 10.0);
        model.addAttribute("feedLabel", engine.feedLabel());
        model.addAttribute("stockCount", engine.listStocks().size());
        model.addAttribute("totalOrders", orderDao.countAll());
        model.addAttribute("openOrders", orderDao.countOpen());
        model.addAttribute("totalTrades", tradeDao.countAll());
        model.addAttribute("totalTurnover", Math.round(tradeDao.totalTurnover() * 100.0) / 100.0);
        model.addAttribute("users", safeUsers());
        model.addAttribute("audit", miscDao.recentAudit(50));
        return "admin";
    }

    @PostMapping("/admin/engine")
    public String engineControl(@RequestParam String action, HttpSession session, RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        String msg = "Engine action applied: " + action;
        switch (action) {
            case "start" -> { engine.setRunning(true); msg = "Market engine resumed."; }
            case "pause" -> { engine.setRunning(false); msg = "Market engine paused."; }
            case "calm" -> { engine.setVolatilityMode(MarketEngine.VolatilityMode.CALM); msg = "Volatility set to CALM (10% ann.)."; }
            case "normal" -> { engine.setVolatilityMode(MarketEngine.VolatilityMode.NORMAL); msg = "Volatility set to NORMAL (16% ann.)."; }
            case "wild" -> { engine.setVolatilityMode(MarketEngine.VolatilityMode.WILD); msg = "Volatility set to WILD (45% ann.)."; }
            case "news" -> {
                String headline = engine.fireRandomNews();
                if (headline != null) {
                    miscDao.audit(uid, "NEWS_FIRED", headline);
                    msg = "News event fired: " + headline;
                }
            }
        }
        miscDao.audit(uid, "ENGINE_" + action.toUpperCase(), null);
        ra.addFlashAttribute("success", msg);
        return "redirect:/admin";
    }

    @GetMapping("/admin/leaderboard")
    public String leaderboard(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) model.addAttribute("unread", miscDao.unreadCount(uid));
        model.addAttribute("title", "Leaderboard");
        model.addAttribute("rows", leaderboardRows());
        return "leaderboard";
    }

    private List<Map<String, Object>> safeUsers() {
        try {
            var users = userDao.findAll();
            List<Map<String, Object>> out = new ArrayList<>();
            for (UserDao.UserRow u : users) {
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("id", u.id);
                m.put("username", u.username);
                m.put("fullName", u.fullName);
                m.put("email", u.email);
                m.put("role", u.role);
                m.put("cashBalance", u.cashBalance);
                m.put("lastLoginAt", u.lastLoginAt == null ? "Never" : u.lastLoginAt.toString().replace('T', ' ').substring(0, 16));
                out.add(m);
            }
            return out;
        } catch (Exception e) {
            return List.of();
        }
    }

    private List<Map<String, Object>> leaderboardRows() {
        List<Map<String, Object>> rows = new ArrayList<>();
        try {
            var allPositions = positionDao.findAll();
            for (UserDao.UserRow u : userDao.findAll()) {
                double mv = 0;
                int openPos = 0;
                for (com.tradesense.model.Position p : allPositions) {
                    if (p.getUserId() == u.id && p.getQuantity() != 0) {
                        mv += p.getQuantity() * engine.lastPrice(p.getSymbol());
                        openPos++;
                    }
                }
                double equity = u.cashBalance + mv;
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("username", u.username);
                m.put("fullName", u.fullName);
                m.put("role", u.role);
                m.put("cash", Math.round(u.cashBalance * 100.0) / 100.0);
                m.put("marketValue", Math.round(mv * 100.0) / 100.0);
                m.put("openPositions", openPos);
                m.put("trades", tradeDao.countByUser(u.id));
                m.put("equity", Math.round(equity * 100.0) / 100.0);
                m.put("returnPct", Math.round((equity - 1_000_000) / 1_000_000 * 10000.0) / 100.0);
                rows.add(m);
            }
            rows.sort((a, b) -> Double.compare((Double) b.get("equity"), (Double) a.get("equity")));
        } catch (Exception ignored) {
        }
        return rows;
    }
}
