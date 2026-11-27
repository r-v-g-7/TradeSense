package com.tradesense.trade;

import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.OrderDao;
import com.tradesense.market.MarketEngine;
import org.springframework.scheduling.annotation.Scheduled;

/**
 * Background jobs: periodic equity snapshots for every user, spontaneous
 * news events, daily-order expiry cleanup, and Yahoo Finance OHLCV sync.
 */
public class ScheduledJobs {

    private final PortfolioService portfolioService;
    private final UserDao userDao;
    private final MarketEngine engine;
    private final MiscDao miscDao;
    private final OrderDao orderDao;

    public ScheduledJobs(PortfolioService portfolioService, UserDao userDao,
                         MarketEngine engine, MiscDao miscDao, OrderDao orderDao) {
        this.portfolioService = portfolioService;
        this.userDao = userDao;
        this.engine = engine;
        this.miscDao = miscDao;
        this.orderDao = orderDao;
    }

    /** One daily candle refresh per symbol per hour, from Yahoo. */
    @Scheduled(fixedRate = 3_600_000, initialDelay = 600_000)
    public void refreshDailyCandles() {
        try {
            com.tradesense.market.YahooFeedService feed = new com.tradesense.market.YahooFeedService();
            var jdbc = jdbcTemplate();
            if (jdbc == null) return;
            for (com.tradesense.model.Stock s : engine.listStocks()) {
                try {
                    var hist = feed.fetchDailyHistory(s.getSymbol(), "5d");
                    if (hist != null && !hist.isEmpty()) {
                        for (var k : hist) {
                            jdbc.update("MERGE INTO candles (symbol, bar_interval, ts, open, high, low, close, volume) "
                                    + "KEY(symbol, bar_interval, ts) VALUES (?,?,?,?,?,?,?,?)",
                                    k.getSymbol(), "1d", java.sql.Timestamp.valueOf(k.getTs()),
                                    k.getOpen(), k.getHigh(), k.getLow(), k.getClose(),
                                    k.getVolume());
                        }
                    }
                } catch (Exception ignored) {
                }
            }
        } catch (Exception ignored) {
        }
    }

    private org.springframework.jdbc.core.JdbcTemplate jdbcTemplate() {
        try {
            var ctx = org.springframework.web.context.ContextLoader
                    .getCurrentWebApplicationContext();
            if (ctx == null) return null;
            return ctx.getBean(org.springframework.jdbc.core.JdbcTemplate.class);
        } catch (Exception e) {
            return null;
        }
    }

    /** Equity snapshot for all users every 30 seconds. */
    @Scheduled(fixedRate = 30_000)
    public void equitySnapshots() {
        try {
            for (UserDao.UserRow u : userDao.findAll()) {
                portfolioService.recordEquitySnapshot(u.id);
            }
        } catch (Exception ignored) {
        }
    }

    /** A spontaneous news event every ~2 minutes. */
    @Scheduled(fixedRate = 120_000)
    public void spontaneousNews() {
        try {
            engine.fireRandomNews();
        } catch (Exception ignored) {
        }
    }

    /** Expire DAY orders older than 24h. */
    @Scheduled(fixedRate = 3_600_000)
    public void expireDayOrders() {
        try {
            int expired = orderDao.expireDayOrders();
            if (expired > 0) {
                miscDao.audit(null, "EXPIRE_DAY_ORDERS", expired + " DAY order(s) expired");
            }
        } catch (Exception ignored) {
        }
    }

    /**
     * Refresh daily candles + prev closes from Yahoo every 30 minutes so
     * charts and change-% stay current even while the market is closed.
     */
    @Scheduled(initialDelay = 60_000, fixedRate = 1_800_000)
    public void refreshDailyHistory() {
        try {
            com.tradesense.market.YahooFeedService feed =
                    new com.tradesense.market.YahooFeedService();
            for (com.tradesense.model.Stock s : engine.listStocks()) {
                try {
                    var hist = feed.fetchDailyHistory(s.getSymbol(), "1mo");
                    if (hist != null && !hist.isEmpty()) {
                        var last = hist.get(hist.size() - 1);
                        s.setPrevClose(last.getClose());
                        if (last.getClose() > 0) {
                            s.setReferencePrice(last.getClose());
                        }
                    }
                    if (!com.tradesense.market.YahooFeedService.isMarketOpen()) {
                        var q = feed.fetchQuote(s.getSymbol());
                        if (q != null && q.price > 0) {
                            engine.applyClosedPrice(s.getSymbol(), q.price,
                                    q.prevClose, q.dayHigh, q.dayLow, q.volume);
                        }
                    }
                } catch (Exception ignored) {
                }
            }
        } catch (Exception ignored) {
        }
    }
}
