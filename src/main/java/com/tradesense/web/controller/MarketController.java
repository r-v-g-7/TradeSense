package com.tradesense.web.controller;

import com.tradesense.dao.CandleDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.market.YahooFeedService;
import com.tradesense.ta.TechnicalAnalysisService;
import com.tradesense.trade.PortfolioService;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;

import java.util.List;
import java.util.Map;

/** Dashboard, market screener, stock terminal, and JSON market APIs. */
@Controller
public class MarketController {

    private final MarketEngine engine;
    private final CandleDao candleDao;
    private final MiscDao miscDao;
    private final TechnicalAnalysisService ta;
    private final PortfolioService portfolioService;
    private final YahooFeedService feed = new YahooFeedService();

    public MarketController(MarketEngine engine, CandleDao candleDao, MiscDao miscDao,
                            TechnicalAnalysisService ta, PortfolioService portfolioService) {
        this.engine = engine;
        this.candleDao = candleDao;
        this.miscDao = miscDao;
        this.ta = ta;
        this.portfolioService = portfolioService;
    }

    @GetMapping("/dashboard")
    public String dashboard(HttpSession session, Model model) {
        model.addAttribute("title", "Dashboard");
        model.addAttribute("quotes", engine.snapshot());
        model.addAttribute("indexValue", Math.round(engine.indexValue() * 100.0) / 100.0);
        model.addAttribute("regime", engine.getRegime().name());
        model.addAttribute("feedLabel", engine.feedLabel());
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) {
            model.addAttribute("unread", miscDao.unreadCount(uid));
            model.addAttribute("pf", portfolioService.portfolio(uid));
        }
        return "dashboard";
    }

    @GetMapping("/market")
    public String market(HttpSession session, Model model) {
        model.addAttribute("title", "Market");
        model.addAttribute("quotes", engine.snapshot());
        model.addAttribute("feedLabel", engine.feedLabel());
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) model.addAttribute("unread", miscDao.unreadCount(uid));
        return "market";
    }

    @GetMapping("/stock/{symbol}")
    public String stockDetail(@PathVariable String symbol, HttpSession session, Model model) {
        var quote = engine.quoteOf(symbol);
        if (quote == null) {
            return "redirect:/market";
        }
        Long uid = (Long) session.getAttribute("userId");
        if (uid != null) model.addAttribute("unread", miscDao.unreadCount(uid));
        List<com.tradesense.model.Candle> candles;
        try {
            candles = candleDao.findDaily(symbol, 260);
        } catch (Exception e) {
            candles = List.of();
        }
        var analysis = ta.analyze(symbol, candles);
        model.addAttribute("title", symbol);
        model.addAttribute("quote", quote);
        model.addAttribute("feedLabel", engine.feedLabel());
        model.addAttribute("candlesJson", CandleJson.dailyJson(candles));
        model.addAttribute("analysis", analysis);
        return "stock";
    }

    @GetMapping("/api/quotes")
    @ResponseBody
    public List<Map<String, Object>> quotes() {
        return engine.snapshot();
    }

    /** Candle series as JSON for the chart (secured by AuthFilter). */
    @GetMapping(value = "/api/candles/{symbol}", produces = "application/json")
    @ResponseBody
    public String candlesApi(@PathVariable String symbol,
                             @RequestParam(defaultValue = "1d") String interval) {
        try {
            List<com.tradesense.model.Candle> candles;
            if ("1m".equals(interval)) {
                candles = feed.fetchCandles(symbol, "1d", "1m");
                if (candles != null && !candles.isEmpty()) {
                    return CandleJson.intradayJson(candles);
                }
            }
            candles = candleDao.findDaily(symbol, 260);
            return CandleJson.dailyJson(candles);
        } catch (Exception e) {
            return "[]";
        }
    }

    /**
     * OHLC series in Lightweight-Charts JSON for any Yahoo range/interval.
     * Falls back cleanly to database-stored daily candles whenever Yahoo
     * intraday data is unavailable (market closed or offline demo).
     */
    @GetMapping(value = "/api/ohlc/{symbol}", produces = "application/json")
    @ResponseBody
    public String ohlcApi(@PathVariable String symbol,
                          @RequestParam(defaultValue = "1mo") String range,
                          @RequestParam(defaultValue = "1d") String interval) {
        try {
            boolean daily = "1d".equals(interval) || "1wk".equals(interval)
                    || "1mo".equals(interval);
            var candles = feed.fetchCandles(symbol, range, interval);
            if (candles != null && !candles.isEmpty()) {
                return daily ? CandleJson.dailyJson(candles) : CandleJson.intradayJson(candles);
            }
            int limit = switch (range) {
                case "1d", "5d" -> 30;
                case "1mo" -> 45;
                case "6mo" -> 140;
                default -> 260;
            };
            var dbCandles = candleDao.findDaily(symbol, limit);
            return CandleJson.dailyJson(dbCandles);
        } catch (Exception e) {
            try {
                return CandleJson.dailyJson(candleDao.findDaily(symbol, 180));
            } catch (Exception ignored) {
                return "[]";
            }
        }
    }

    /** Intraday candles straight from Yahoo (1m granularity, today) with DB fallback. */
    @GetMapping(value = "/api/intraday/{symbol}", produces = "application/json")
    @ResponseBody
    public String intradayApi(@PathVariable String symbol) {
        try {
            var bars = feed.fetchCandles(symbol, "1d", "1m");
            if (bars != null && !bars.isEmpty()) {
                return CandleJson.intradayJson(bars);
            }
            return CandleJson.dailyJson(candleDao.findDaily(symbol, 60));
        } catch (Exception e) {
            return "[]";
        }
    }
}
