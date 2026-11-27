package com.tradesense.web.controller;

import com.tradesense.dao.spring.MiscDao;
import com.tradesense.market.MarketEngine;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.LinkedHashMap;
import java.util.Map;

/** Watchlist and server-side price alerts. */
@Controller
public class WatchlistController {

    private final MiscDao miscDao;
    private final MarketEngine engine;

    public WatchlistController(MiscDao miscDao, MarketEngine engine) {
        this.miscDao = miscDao;
        this.engine = engine;
    }

    @GetMapping("/watchlist")
    public String watchlist(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        model.addAttribute("title", "Watchlist");
        model.addAttribute("unread", miscDao.unreadCount(uid));
        var symbols = miscDao.watchlist(uid);
        model.addAttribute("symbols", symbols);
        var quotes = engine.snapshot();
        Map<String, Map<String, Object>> quoteMap = new LinkedHashMap<>();
        for (Map<String, Object> q : quotes) {
            quoteMap.put(String.valueOf(q.get("symbol")), q);
        }
        model.addAttribute("quotes", quotes);
        model.addAttribute("quoteMap", quoteMap);
        model.addAttribute("alerts", miscDao.alertsByUser(uid));
        return "watchlist";
    }

    @PostMapping("/watchlist/add")
    public String add(@RequestParam String symbol, HttpSession session, RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        if (engine.hasSymbol(symbol)) {
            miscDao.addToWatchlist(uid, symbol);
            ra.addFlashAttribute("success", symbol + " added to watchlist.");
        }
        return "redirect:/watchlist";
    }

    @PostMapping("/watchlist/remove")
    public String remove(@RequestParam String symbol, HttpSession session, RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        miscDao.removeFromWatchlist(uid, symbol);
        ra.addFlashAttribute("success", symbol + " removed from watchlist.");
        return "redirect:/watchlist";
    }

    @PostMapping("/alerts")
    public String createAlert(@RequestParam String symbol,
                              @RequestParam String direction,
                              @RequestParam double threshold,
                              HttpSession session,
                              RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        if (!engine.hasSymbol(symbol) || threshold <= 0) {
            ra.addFlashAttribute("error", "Enter a valid symbol and positive threshold price.");
        } else if (!"ABOVE".equals(direction) && !"BELOW".equals(direction)) {
            ra.addFlashAttribute("error", "Invalid alert direction.");
        } else {
            miscDao.createAlert(uid, symbol, direction, threshold);
            miscDao.notify(uid, String.format("Alert set: %s %s Rs %.2f", symbol, direction, threshold), "ALERT");
            ra.addFlashAttribute("success", String.format("Alert created: %s %s Rs %.2f", symbol, direction, threshold));
        }
        return "redirect:/watchlist";
    }

    @PostMapping("/alerts/cancel")
    public String cancelAlert(@RequestParam long alertId, HttpSession session, RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        if (miscDao.cancelAlert(alertId, uid) > 0) {
            ra.addFlashAttribute("success", "Alert #" + alertId + " cancelled.");
        }
        return "redirect:/watchlist";
    }
}
