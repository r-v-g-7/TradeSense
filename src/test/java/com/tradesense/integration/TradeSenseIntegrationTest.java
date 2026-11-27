package com.tradesense.integration;

import com.tradesense.dao.CandleDao;
import com.tradesense.dao.ConnectionManager;
import com.tradesense.dao.StockDao;
import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.OrderDao;
import com.tradesense.dao.spring.PositionDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.model.Candle;
import com.tradesense.model.Order;
import com.tradesense.model.Position;
import com.tradesense.model.Stock;
import com.tradesense.model.Tick;
import com.tradesense.trade.MatchingService;
import com.tradesense.trade.PortfolioService;
import com.tradesense.web.controller.PasswordHasher;
import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import org.junit.jupiter.api.*;
import org.springframework.jdbc.core.JdbcTemplate;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;

import static org.junit.jupiter.api.Assertions.*;

public class TradeSenseIntegrationTest {

    private static HikariDataSource ds;
    private static JdbcTemplate jdbc;
    private static ConnectionManager cm;
    private static UserDao userDao;
    private static StockDao stockDao;
    private static CandleDao candleDao;
    private static OrderDao orderDao;
    private static TradeDao tradeDao;
    private static PositionDao positionDao;
    private static MiscDao miscDao;

    private MarketEngine engine;
    private PortfolioService portfolioService;
    private MatchingService matchingService;
    private long traderId;

    @BeforeAll
    static void initDb() throws Exception {
        HikariConfig cfg = new HikariConfig();
        cfg.setJdbcUrl("jdbc:h2:mem:tradesense_test;MODE=MySQL;DB_CLOSE_DELAY=-1");
        cfg.setUsername("sa");
        cfg.setPassword("");
        cfg.setMaximumPoolSize(10);
        ds = new HikariDataSource(cfg);
        jdbc = new JdbcTemplate(ds);
        cm = new ConnectionManager(ds);
        userDao = new UserDao(cm);
        stockDao = new StockDao(cm);
        candleDao = new CandleDao(cm);
        orderDao = new OrderDao(jdbc);
        tradeDao = new TradeDao(jdbc);
        positionDao = new PositionDao(jdbc);
        miscDao = new MiscDao(jdbc);

        String schema = Files.readString(Path.of("src/main/resources/schema.sql"), StandardCharsets.UTF_8);
        for (String stmt : schema.split(";")) {
            String s = stmt.trim();
            if (!s.isEmpty()) jdbc.update(s);
        }
    }

    @AfterAll
    static void closeDb() {
        if (ds != null) ds.close();
    }

    @BeforeEach
    void resetFixture() throws Exception {
        jdbc.update("SET REFERENTIAL_INTEGRITY FALSE");
        for (String tbl : new String[]{"trades", "orders", "positions", "watchlist", "price_alerts",
                "notifications", "equity_curve", "audit_log", "candles", "stocks", "users"}) {
            jdbc.update("TRUNCATE TABLE " + tbl);
        }
        jdbc.update("SET REFERENTIAL_INTEGRITY TRUE");

        UserDao.UserRow u = new UserDao.UserRow();
        u.username = "trader1";
        u.passwordHash = PasswordHasher.hash("Trader123");
        u.fullName = "Aarav Verma";
        u.email = "aarav@tradesense.local";
        u.role = "TRADER";
        u.cashBalance = 1_000_000.0;
        userDao.insert(u);
        traderId = userDao.findByUsername("trader1").id;

        Stock tcs = new Stock("TCS", "Tata Consultancy Services", "IT", 3800.0, 0.22, 0.85, 3_600_000_000L);
        tcs.setPrevClose(3800.0);
        Stock infy = new Stock("INFY", "Infosys", "IT", 1600.0, 0.25, 0.90, 4_100_000_000L);
        infy.setPrevClose(1600.0);
        Stock hdfc = new Stock("HDFCBANK", "HDFC Bank", "Banking", 1700.0, 0.18, 0.95, 7_600_000_000L);
        hdfc.setPrevClose(1700.0);
        stockDao.insert(tcs);
        stockDao.insert(infy);
        stockDao.insert(hdfc);

        engine = new MarketEngine();
        engine.addStock(tcs);
        engine.addStock(infy);
        engine.addStock(hdfc);
        portfolioService = new PortfolioService(positionDao, tradeDao, miscDao, engine, userDao);
        matchingService = new MatchingService(orderDao, tradeDao, positionDao, miscDao, engine, userDao, portfolioService);
    }

    private Order makeOrder(String sym, Order.Side side, Order.Type type, int qty, double lim, double stop, double trail) {
        Order o = new Order();
        o.setUserId(traderId);
        o.setSymbol(sym);
        o.setSide(side);
        o.setType(type);
        o.setQuantity(qty);
        o.setLimitPrice(lim);
        o.setStopPrice(stop);
        o.setTrailPercent(trail);
        o.setTrailRefPrice(engine.lastPrice(sym));
        o.setTif(Order.Tif.DAY);
        o.setStatus(Order.Status.OPEN);
        orderDao.insert(o);
        return orderDao.findById(o.getId());
    }

    @Test
    @DisplayName("IT-01 User registration storage and case-insensitive email lookup")
    void it01UserStorage() throws Exception {
        UserDao.UserRow row = userDao.findByEmail("AARAV@TRADESENSE.LOCAL");
        System.out.println("ACTUAL IT-01: id=" + row.id + ", user=" + row.username
                + ", cash=" + row.cashBalance + ", hashPrefix=" + row.passwordHash.substring(0, 14));
        assertNotNull(row);
        assertEquals("trader1", row.username);
        assertEquals(1_000_000.0, row.cashBalance, 1e-6);
        assertTrue(row.passwordHash.startsWith("pbkdf2:210000:"));
    }

    @Test
    @DisplayName("IT-02 Batch candle insert and ascending daily retrieval")
    void it02CandlesBatch() throws Exception {
        LocalDateTime base = LocalDateTime.of(2026, 10, 1, 15, 30);
        List<Candle> batch = List.of(
                new Candle("TCS", "1d", base, 3780, 3810, 3770, 3800, 120000),
                new Candle("TCS", "1d", base.plusDays(1), 3800, 3840, 3795, 3830, 150000),
                new Candle("TCS", "1d", base.plusDays(2), 3830, 3860, 3820, 3850, 140000)
        );
        candleDao.insertBatch(batch);
        List<Candle> fetched = candleDao.findDaily("TCS", 10);
        System.out.println("ACTUAL IT-02: inserted=3, fetched=" + fetched.size()
                + ", firstClose=" + fetched.get(0).getClose() + ", lastClose=" + fetched.get(2).getClose());
        assertEquals(3, fetched.size());
        assertEquals(3800.0, fetched.get(0).getClose());
        assertEquals(3850.0, fetched.get(2).getClose());
    }

    @Test
    @DisplayName("IT-03 MARKET BUY fill applies slippage, commission, cash debit and position")
    void it03MarketBuyFill() throws Exception {
        Order o = makeOrder("TCS", Order.Side.BUY, Order.Type.MARKET, 10, 0, 0, 0);
        matchingService.processOrder(o);
        Order after = orderDao.findById(o.getId());
        Position pos = positionDao.findByUserAndSymbol(traderId, "TCS");
        UserDao.UserRow u = userDao.findById(traderId);
        double expectedPx = MatchingService.executionPrice(Order.Type.MARKET, Order.Side.BUY, 3800.0);
        double expectedComm = MatchingService.commissionFor(expectedPx * 10);
        System.out.printf("ACTUAL IT-03: status=%s, fillPx=%.2f, qty=%d, cash=%.2f, comm=%.2f%n",
                after.getStatus(), pos.getAvgCost(), pos.getQuantity(), u.cashBalance, expectedComm);
        assertEquals(Order.Status.FILLED, after.getStatus());
        assertEquals(10, pos.getQuantity());
        assertEquals(expectedPx, pos.getAvgCost(), 1e-4);
        assertEquals(1_000_000.0 - expectedPx * 10 - expectedComm, u.cashBalance, 0.01);
    }

    @Test
    @DisplayName("IT-04 Average-cost accounting across two BUY fills at different prices")
    void it04AverageCost() {
        Order o1 = makeOrder("INFY", Order.Side.BUY, Order.Type.LIMIT, 10, 1600.0, 0, 0);
        matchingService.fillOrder(o1, 1600.0, 10);
        engine.applyClosedPrice("INFY", 1700.0, 1600.0, 1710.0, 1590.0, 50000);
        Order o2 = makeOrder("INFY", Order.Side.BUY, Order.Type.LIMIT, 10, 1700.0, 0, 0);
        matchingService.fillOrder(o2, 1700.0, 10);
        Position pos = positionDao.findByUserAndSymbol(traderId, "INFY");
        System.out.printf("ACTUAL IT-04: qty=%d, avgCost=%.2f (expected 1650.00)%n", pos.getQuantity(), pos.getAvgCost());
        assertEquals(20, pos.getQuantity());
        assertEquals(1650.0, pos.getAvgCost(), 1e-4);
    }

    @Test
    @DisplayName("IT-05 Full SELL realizes P&L and preserves it after position closes to zero")
    void it05SellRealizedPnl() {
        Order buy = makeOrder("INFY", Order.Side.BUY, Order.Type.LIMIT, 10, 1600.0, 0, 0);
        matchingService.fillOrder(buy, 1600.0, 10);
        Order sell = makeOrder("INFY", Order.Side.SELL, Order.Type.LIMIT, 10, 1700.0, 0, 0);
        matchingService.fillOrder(sell, 1700.0, 10);
        Map<String, Object> pf = portfolioService.portfolio(traderId);
        double expectedRealized = (1700.0 - 1600.0) * 10 - MatchingService.commissionFor(17000.0);
        System.out.printf("ACTUAL IT-05: openHoldings=%d, realizedPnl=%.2f, winRate=%.1f%%%n",
                ((List<?>) pf.get("holdings")).size(), (Double) pf.get("realizedPnl"), (Double) pf.get("winRate"));
        assertEquals(0, ((List<?>) pf.get("holdings")).size());
        assertEquals(expectedRealized, (Double) pf.get("realizedPnl"), 0.01);
        assertEquals(100.0, (Double) pf.get("winRate"), 0.01);
    }

    @Test
    @DisplayName("IT-06 LIMIT BUY rests OPEN above limit and fills when price crosses below")
    void it06LimitBuy() {
        Order o = makeOrder("TCS", Order.Side.BUY, Order.Type.LIMIT, 5, 3700.0, 0, 0);
        matchingService.processOrder(o); // last=3800 > 3700 -> stays OPEN
        assertEquals(Order.Status.OPEN, orderDao.findById(o.getId()).getStatus());
        engine.applyClosedPrice("TCS", 3690.0, 3800.0, 3800.0, 3690.0, 10000);
        matchingService.processOrder(orderDao.findById(o.getId()));
        Order filled = orderDao.findById(o.getId());
        System.out.println("ACTUAL IT-06: at 3800 -> OPEN; at 3690 -> " + filled.getStatus()
                + ", tradePrice=" + tradeDao.findByUser(traderId, 5).get(0).getPrice());
        assertEquals(Order.Status.FILLED, filled.getStatus());
        assertEquals(3690.0, tradeDao.findByUser(traderId, 5).get(0).getPrice(), 0.01);
    }

    @Test
    @DisplayName("IT-07 LIMIT SELL rests OPEN below limit and fills when price crosses above")
    void it07LimitSell() {
        Order buy = makeOrder("TCS", Order.Side.BUY, Order.Type.LIMIT, 5, 3800.0, 0, 0);
        matchingService.fillOrder(buy, 3800.0, 5);
        Order sell = makeOrder("TCS", Order.Side.SELL, Order.Type.LIMIT, 5, 3900.0, 0, 0);
        matchingService.processOrder(sell);
        assertEquals(Order.Status.OPEN, orderDao.findById(sell.getId()).getStatus());
        engine.applyClosedPrice("TCS", 3920.0, 3800.0, 3920.0, 3800.0, 10000);
        matchingService.processOrder(orderDao.findById(sell.getId()));
        Order filled = orderDao.findById(sell.getId());
        System.out.println("ACTUAL IT-07: at 3800 -> OPEN; at 3920 -> " + filled.getStatus());
        assertEquals(Order.Status.FILLED, filled.getStatus());
    }

    @Test
    @DisplayName("IT-08 STOP and STOP_LIMIT trigger conditions")
    void it08StopAndStopLimit() {
        Order buy = makeOrder("INFY", Order.Side.BUY, Order.Type.LIMIT, 10, 1600.0, 0, 0);
        matchingService.fillOrder(buy, 1600.0, 10);
        Order stopLimit = makeOrder("INFY", Order.Side.SELL, Order.Type.STOP_LIMIT, 5, 1540.0, 1550.0, 0);
        // Price drops to 1530: triggers stop (<=1550) but fails limit (<1540)
        engine.applyClosedPrice("INFY", 1530.0, 1600.0, 1600.0, 1530.0, 10000);
        matchingService.processOrder(orderDao.findById(stopLimit.getId()));
        assertEquals(Order.Status.OPEN, orderDao.findById(stopLimit.getId()).getStatus());
        // Price bounces to 1545: satisfies stop (<=1550) AND limit (>=1540)
        engine.applyClosedPrice("INFY", 1545.0, 1600.0, 1600.0, 1530.0, 12000);
        matchingService.processOrder(orderDao.findById(stopLimit.getId()));
        Order filled = orderDao.findById(stopLimit.getId());
        System.out.println("ACTUAL IT-08: at 1530 -> OPEN (below limit 1540); at 1545 -> " + filled.getStatus());
        assertEquals(Order.Status.FILLED, filled.getStatus());
    }

    @Test
    @DisplayName("IT-09 TRAILING_STOP ratchets peak reference upward and executes on pullback")
    void it09TrailingStop() {
        Order buy = makeOrder("HDFCBANK", Order.Side.BUY, Order.Type.LIMIT, 10, 1700.0, 0, 0);
        matchingService.fillOrder(buy, 1700.0, 10);
        Order tr = makeOrder("HDFCBANK", Order.Side.SELL, Order.Type.TRAILING_STOP, 10, 0, 0, 2.0);
        // Price rises to 2000 -> ratchets trailRef to 2000, stays OPEN
        engine.applyClosedPrice("HDFCBANK", 2000.0, 1700.0, 2000.0, 1700.0, 10000);
        matchingService.processOrder(orderDao.findById(tr.getId()));
        Order ratcheted = orderDao.findById(tr.getId());
        assertEquals(2000.0, ratcheted.getTrailRefPrice(), 0.01);
        assertEquals(Order.Status.OPEN, ratcheted.getStatus());
        // Price drops 2.5% to 1950 (<= 2000 * 0.98 = 1960) -> fills
        engine.applyClosedPrice("HDFCBANK", 1950.0, 1700.0, 2000.0, 1700.0, 15000);
        matchingService.processOrder(orderDao.findById(tr.getId()));
        Order filled = orderDao.findById(tr.getId());
        System.out.printf("ACTUAL IT-09: peakRatchet=%.2f -> OPEN; pullback 1950 -> %s%n",
                ratcheted.getTrailRefPrice(), filled.getStatus());
        assertEquals(Order.Status.FILLED, filled.getStatus());
    }

    @Test
    @DisplayName("IT-10 Concurrent optimistic-locking fill prevents double execution")
    void it10ConcurrentOptimisticLocking() throws Exception {
        Order o = makeOrder("TCS", Order.Side.BUY, Order.Type.MARKET, 10, 0, 0, 0);
        Order snapshot1 = orderDao.findById(o.getId());
        Order snapshot2 = orderDao.findById(o.getId());

        ExecutorService pool = Executors.newFixedThreadPool(2);
        CountDownLatch go = new CountDownLatch(1);
        AtomicInteger succeeded = new AtomicInteger();
        AtomicInteger conflicted = new AtomicInteger();

        Runnable r1 = () -> {
            try { go.await(); } catch (InterruptedException ignored) {}
            if (matchingService.fillOrder(snapshot1, 3800.0, 10)) succeeded.incrementAndGet();
            else conflicted.incrementAndGet();
        };
        Runnable r2 = () -> {
            try { go.await(); } catch (InterruptedException ignored) {}
            if (matchingService.fillOrder(snapshot2, 3800.0, 10)) succeeded.incrementAndGet();
            else conflicted.incrementAndGet();
        };
        Future<?> f1 = pool.submit(r1);
        Future<?> f2 = pool.submit(r2);
        go.countDown();
        f1.get();
        f2.get();
        pool.shutdown();

        int trades = tradeDao.countByUser(traderId);
        int version = orderDao.findById(o.getId()).getVersion();
        System.out.printf("ACTUAL IT-10: succeeded=%d, conflicted=%d, trades=%d, orderVersion=%d%n",
                succeeded.get(), conflicted.get(), trades, version);
        assertEquals(1, succeeded.get());
        assertEquals(1, conflicted.get());
        assertEquals(1, trades);
        assertEquals(1, version);
    }

    @Test
    @DisplayName("IT-11 Execution-time insufficient funds guard rejects BUY order cleanly")
    void it11InsufficientFundsRejected() throws Exception {
        userDao.updateCashBalance(traderId, 1000.0);
        Order o = makeOrder("TCS", Order.Side.BUY, Order.Type.MARKET, 10, 0, 0, 0);
        boolean filled = matchingService.fillOrder(o, 3800.0, 10);
        Order after = orderDao.findById(o.getId());
        System.out.println("ACTUAL IT-11: filled=" + filled + ", status=" + after.getStatus()
                + ", cashUnchanged=" + userDao.findById(traderId).cashBalance);
        assertFalse(filled);
        assertEquals(Order.Status.REJECTED, after.getStatus());
        assertEquals(1000.0, userDao.findById(traderId).cashBalance, 0.01);
    }

    @Test
    @DisplayName("IT-12 Execution-time insufficient holdings guard rejects SELL order cleanly")
    void it12InsufficientHoldingsRejected() {
        Order sell = makeOrder("TCS", Order.Side.SELL, Order.Type.MARKET, 5, 0, 0, 0);
        boolean filled = matchingService.fillOrder(sell, 3800.0, 5);
        Order after = orderDao.findById(sell.getId());
        System.out.println("ACTUAL IT-12: filled=" + filled + ", status=" + after.getStatus());
        assertFalse(filled);
        assertEquals(Order.Status.REJECTED, after.getStatus());
    }

    @Test
    @DisplayName("IT-13 Order cancellation prevents subsequent fill")
    void it13OrderCancel() {
        Order o = makeOrder("TCS", Order.Side.BUY, Order.Type.LIMIT, 5, 3700.0, 0, 0);
        int cancelled = orderDao.cancel(o.getId(), traderId);
        Order stale = o; // still holds version=0
        boolean filled = matchingService.fillOrder(stale, 3690.0, 5);
        System.out.println("ACTUAL IT-13: cancelledRows=" + cancelled + ", postCancelFill=" + filled
                + ", status=" + orderDao.findById(o.getId()).getStatus());
        assertEquals(1, cancelled);
        assertFalse(filled);
        assertEquals(Order.Status.CANCELLED, orderDao.findById(o.getId()).getStatus());
    }

    @Test
    @DisplayName("IT-14 DAY order expiry expires >24h DAY orders while preserving GTC orders")
    void it14ExpireDayOrders() {
        Order dayOrd = makeOrder("TCS", Order.Side.BUY, Order.Type.LIMIT, 5, 3000.0, 0, 0);
        Order gtcOrd = new Order();
        gtcOrd.setUserId(traderId); gtcOrd.setSymbol("TCS"); gtcOrd.setSide(Order.Side.BUY);
        gtcOrd.setType(Order.Type.LIMIT); gtcOrd.setQuantity(5); gtcOrd.setLimitPrice(3000.0);
        gtcOrd.setTif(Order.Tif.GTC); gtcOrd.setStatus(Order.Status.OPEN);
        orderDao.insert(gtcOrd);
        Timestamp oldTs = Timestamp.valueOf(LocalDateTime.now().minusHours(26));
        jdbc.update("UPDATE orders SET placed_at = ?", oldTs);

        int expired = orderDao.expireDayOrders();
        System.out.println("ACTUAL IT-14: expiredCount=" + expired
                + ", dayStatus=" + orderDao.findById(dayOrd.getId()).getStatus()
                + ", gtcStatus=" + orderDao.findById(gtcOrd.getId()).getStatus());
        assertEquals(1, expired);
        assertEquals(Order.Status.EXPIRED, orderDao.findById(dayOrd.getId()).getStatus());
        assertEquals(Order.Status.OPEN, orderDao.findById(gtcOrd.getId()).getStatus());
    }

    @Test
    @DisplayName("IT-15 Watchlist MERGE, price alert trigger, and PortfolioService analytics")
    void it15WatchlistAlertsAndPortfolio() {
        miscDao.addToWatchlist(traderId, "TCS");
        miscDao.addToWatchlist(traderId, "TCS"); // idempotent MERGE
        miscDao.addToWatchlist(traderId, "HDFCBANK");
        assertEquals(2, miscDao.watchlist(traderId).size());

        miscDao.createAlert(traderId, "TCS", "ABOVE", 3850.0);
        matchingService.checkAlerts(List.of(new Tick("TCS", 3860.0, 1000, LocalDateTime.now())));
        var alerts = miscDao.alertsByUser(traderId);
        assertEquals("TRIGGERED", alerts.get(0).get("STATUS"));

        Order b1 = makeOrder("TCS", Order.Side.BUY, Order.Type.LIMIT, 10, 3800.0, 0, 0);
        matchingService.fillOrder(b1, 3800.0, 10);
        Order b2 = makeOrder("HDFCBANK", Order.Side.BUY, Order.Type.LIMIT, 10, 1700.0, 0, 0);
        matchingService.fillOrder(b2, 1700.0, 10);
        // Record two distinct equity timestamps for Sharpe/MDD
        jdbc.update("INSERT INTO equity_curve (user_id, ts, equity) VALUES (?,?,?)",
                traderId, Timestamp.valueOf(LocalDateTime.now().minusMinutes(5)), 1_000_000.0);
        jdbc.update("INSERT INTO equity_curve (user_id, ts, equity) VALUES (?,?,?)",
                traderId, Timestamp.valueOf(LocalDateTime.now().minusMinutes(2)), 1_012_000.0);

        Map<String, Object> pf = portfolioService.portfolio(traderId);
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> alloc = (List<Map<String, Object>>) pf.get("sectorAllocation");
        System.out.printf("ACTUAL IT-15: watchlist=%d, alert=%s, metricsAvailable=%s, sectors=%d (top=%s %.1f%%)%n",
                miscDao.watchlist(traderId).size(), alerts.get(0).get("STATUS"),
                pf.get("metricsAvailable"), alloc.size(), alloc.get(0).get("sector"), (Double) alloc.get(0).get("pctOfMv"));
        assertEquals(Boolean.TRUE, pf.get("metricsAvailable"));
        assertEquals(2, alloc.size());
        assertTrue((Double) alloc.get(0).get("pctOfMv") > 60.0);
    }
}
