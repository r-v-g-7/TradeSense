package com.tradesense.web.controller;

import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.OrderDao;
import com.tradesense.dao.spring.PositionDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.model.Order;
import com.tradesense.model.Position;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.LinkedHashMap;
import java.util.Map;

/** Order placement (Post/Redirect/Get), order book, cancellation, and trade history. */
@Controller
public class TradeController {

    private final OrderDao orderDao;
    private final TradeDao tradeDao;
    private final PositionDao positionDao;
    private final MarketEngine engine;
    private final UserDao userDao;
    private final MiscDao miscDao;

    public TradeController(OrderDao orderDao, TradeDao tradeDao, PositionDao positionDao,
                           MarketEngine engine, UserDao userDao, MiscDao miscDao) {
        this.orderDao = orderDao;
        this.tradeDao = tradeDao;
        this.positionDao = positionDao;
        this.engine = engine;
        this.userDao = userDao;
        this.miscDao = miscDao;
    }

    @GetMapping("/trade")
    public String tradePage(@RequestParam(required = false) String symbol,
                            @RequestParam(required = false) String side,
                            HttpSession session, Model model) {
        if (symbol != null && engine.hasSymbol(symbol)) {
            model.addAttribute("preselect", symbol);
        }
        if ("SELL".equalsIgnoreCase(side)) {
            model.addAttribute("preselectSide", "SELL");
        }
        model.addAttribute("title", "Trade");
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) {
            model.addAttribute("unread", miscDao.unreadCount(uid));
            try {
                UserDao.UserRow u = userDao.findById(uid);
                if (u != null) model.addAttribute("cashBalance", u.cashBalance);
            } catch (Exception ignored) {
            }
            Map<String, Integer> heldMap = new LinkedHashMap<>();
            for (Position p : positionDao.findByUser(uid)) {
                heldMap.put(p.getSymbol(), p.getQuantity());
            }
            model.addAttribute("holdingsMap", heldMap);
            model.addAttribute("openOrders", orderDao.findOpenByUser(uid));
        }
        model.addAttribute("quotes", engine.snapshot());
        return "trade";
    }

    @PostMapping("/orders")
    public String placeOrder(@RequestParam String symbol,
                             @RequestParam String side,
                             @RequestParam String type,
                             @RequestParam int qty,
                             @RequestParam(required = false, defaultValue = "0") double limitPrice,
                             @RequestParam(required = false, defaultValue = "0") double stopPrice,
                             @RequestParam(required = false, defaultValue = "0") double trailPercent,
                             @RequestParam(required = false, defaultValue = "DAY") String tif,
                             HttpSession session,
                             RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        String err = null;
        try {
            Order o = new Order();
            o.setUserId(uid);
            o.setSymbol(symbol);
            o.setSide(Order.Side.valueOf(side));
            o.setType(Order.Type.valueOf(type));
            o.setQuantity(qty);
            o.setLimitPrice(limitPrice);
            o.setStopPrice(stopPrice);
            o.setTrailPercent(trailPercent);
            o.setTrailRefPrice(engine.lastPrice(symbol));
            o.setTif(Order.Tif.valueOf(tif));
            o.setStatus(Order.Status.OPEN);

            if (!engine.hasSymbol(symbol)) {
                err = "Unknown symbol " + symbol;
            } else if (qty <= 0 || qty > 100_000) {
                err = "Quantity must be between 1 and 100,000";
            } else if (o.getType() == Order.Type.LIMIT && limitPrice <= 0) {
                err = "LIMIT orders require a positive limit price";
            } else if (o.getType() == Order.Type.STOP && stopPrice <= 0) {
                err = "STOP orders require a positive stop price";
            } else if (o.getType() == Order.Type.STOP_LIMIT && (stopPrice <= 0 || limitPrice <= 0)) {
                err = "STOP-LIMIT orders require both positive stop and limit prices";
            } else if (o.getType() == Order.Type.TRAILING_STOP && (trailPercent <= 0 || trailPercent > 50)) {
                err = "Trailing stop percentage must be between 0.1% and 50%";
            } else if (o.getSide() == Order.Side.BUY) {
                UserDao.UserRow u = userDao.findById(uid);
                double refPrice = (o.getType() == Order.Type.LIMIT || o.getType() == Order.Type.STOP_LIMIT)
                        ? Math.min(limitPrice, engine.lastPrice(symbol) * 1.05)
                        : engine.lastPrice(symbol);
                if (refPrice <= 0) refPrice = engine.lastPrice(symbol);
                double need = refPrice * qty * 1.0015 + 5.0;
                if (u.cashBalance < need) {
                    err = String.format("Insufficient funds: need ~Rs %.2f, available Rs %.2f",
                            need, u.cashBalance);
                }
            } else {
                int held = 0;
                for (Position p : positionDao.findByUser(uid)) {
                    if (p.getSymbol().equals(symbol)) held = p.getQuantity();
                }
                if (held < qty) {
                    err = "You hold only " + held + " " + symbol
                            + " (need " + qty + "). Short selling is not enabled.";
                }
            }

            if (err == null) {
                long id = orderDao.insert(o);
                miscDao.notify(uid, String.format(
                        "Order #%d placed: %s %s %d %s", id, o.getSide(), o.getType(),
                        qty, symbol), "ORDER");
                miscDao.audit(uid, "ORDER_PLACE", String.format(
                        "#%d %s %s %d %s lim=%.2f stop=%.2f", id, side, type, qty, symbol,
                        limitPrice, stopPrice));
                ra.addFlashAttribute("success",
                        String.format("Order #%d placed: %s %d %s (%s)", id, o.getSide(), qty, symbol, o.getType()));
            }
        } catch (Exception e) {
            err = "Order failed: " + e.getMessage();
        }
        if (err != null) {
            ra.addFlashAttribute("error", err);
        }
        return "redirect:/trade?symbol=" + (symbol != null ? symbol : "");
    }

    @GetMapping("/orders")
    public String ordersPage(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        model.addAttribute("title", "Orders");
        model.addAttribute("unread", miscDao.unreadCount(uid));
        model.addAttribute("openOrders", orderDao.findOpenByUser(uid));
        model.addAttribute("history", orderDao.findByUser(uid, 50));
        return "orders";
    }

    @PostMapping("/orders/cancel")
    public String cancelOrder(@RequestParam long orderId, HttpSession session, RedirectAttributes ra) {
        Long uid = (Long) session.getAttribute("userId");
        int n = orderDao.cancel(orderId, uid);
        if (n > 0) {
            miscDao.notify(uid, "Order #" + orderId + " cancelled", "ORDER");
            miscDao.audit(uid, "ORDER_CANCEL", "#" + orderId);
            ra.addFlashAttribute("success", "Order #" + orderId + " cancelled.");
        } else {
            ra.addFlashAttribute("error", "Order #" + orderId + " could not be cancelled (already filled or not found).");
        }
        return "redirect:/orders";
    }

    @GetMapping("/trades")
    public String tradesPage(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        model.addAttribute("title", "Trade History");
        model.addAttribute("unread", miscDao.unreadCount(uid));
        model.addAttribute("trades", tradeDao.findByUser(uid, 100));
        return "trades";
    }
}
