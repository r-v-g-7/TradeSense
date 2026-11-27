package com.tradesense.web.controller;

import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.model.Trade;
import com.tradesense.trade.PortfolioService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

import java.io.IOException;
import java.io.PrintWriter;
import java.util.List;

/** Portfolio page with holdings, P&L, risk metrics, equity curve, and CSV trade export. */
@Controller
public class PortfolioController {

    private final PortfolioService portfolioService;
    private final MiscDao miscDao;
    private final TradeDao tradeDao;

    public PortfolioController(PortfolioService portfolioService, MiscDao miscDao, TradeDao tradeDao) {
        this.portfolioService = portfolioService;
        this.miscDao = miscDao;
        this.tradeDao = tradeDao;
    }

    @GetMapping("/portfolio")
    public String portfolio(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        model.addAttribute("title", "Portfolio");
        model.addAttribute("unread", miscDao.unreadCount(uid));
        model.addAttribute("p", portfolioService.portfolio(uid));
        return "portfolio";
    }

    @GetMapping("/portfolio/export")
    public void exportTradesCsv(HttpSession session, HttpServletResponse resp) throws IOException {
        Long uid = (Long) session.getAttribute("userId");
        resp.setContentType("text/csv; charset=UTF-8");
        resp.setHeader("Content-Disposition", "attachment; filename=\"tradesense-trades.csv\"");
        List<Trade> trades = tradeDao.findByUser(uid, 1000);
        try (PrintWriter out = resp.getWriter()) {
            out.println("TradeID,OrderID,ExecutedAt,Symbol,Side,Quantity,Price,GrossValue,Commission");
            for (Trade t : trades) {
                out.printf("%d,%d,%s,%s,%s,%d,%.2f,%.2f,%.2f%n",
                        t.getId(), t.getOrderId(), t.getExecutedAt(), t.getSymbol(),
                        t.getSide(), t.getQuantity(), t.getPrice(), t.getGrossValue(), t.getCommission());
            }
        }
    }
}
