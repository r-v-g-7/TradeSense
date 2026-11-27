package com.tradesense.config;

import com.tradesense.dao.CandleDao;
import com.tradesense.dao.StockDao;
import com.tradesense.dao.UserDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.model.Candle;
import com.tradesense.model.Stock;
import com.tradesense.web.controller.PasswordHasher;
import org.springframework.jdbc.core.JdbcTemplate;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * Boots the platform on first run: schema, admin + demo accounts,
 * a 20-stock Indian NSE universe, and 1-year daily OHLCV history
 * (fetched from Yahoo Finance with a correlated factor-model fallback)
 * so charts and technical indicators have data immediately.
 */
public class DatabaseSeeder {

    private final StockDao stockDao;
    private final UserDao userDao;
    private final CandleDao candleDao;
    private final MarketEngine engine;
    private final JdbcTemplate jdbc;

    public DatabaseSeeder(StockDao stockDao, UserDao userDao, CandleDao candleDao,
                          MarketEngine engine, JdbcTemplate jdbc) {
        this.stockDao = stockDao;
        this.userDao = userDao;
        this.candleDao = candleDao;
        this.engine = engine;
        this.jdbc = jdbc;
    }

    /** Indian NSE universe: symbol, name, sector, refPrice (INR), vol, beta, shares (millions). */
    private static final Object[][] UNIVERSE = {
        {"TCS",        "Tata Consultancy Services", "IT",             3850, 0.22, 0.85,  3600},
        {"INFY",       "Infosys",                   "IT",             1650, 0.25, 0.90,  4100},
        {"HCLTECH",    "HCL Technologies",          "IT",             1580, 0.24, 0.80,  2700},
        {"HDFCBANK",   "HDFC Bank",                 "Banking",        1680, 0.18, 0.95,  7600},
        {"ICICIBANK",  "ICICI Bank",                "Banking",        1180, 0.21, 1.00,  7000},
        {"SBIN",       "State Bank of India",       "Banking",         820, 0.26, 1.10,  8900},
        {"RELIANCE",   "Reliance Industries",       "Energy",         2950, 0.20, 0.90, 13500},
        {"ONGC",       "Oil & Natural Gas Corp",    "Energy",          265, 0.28, 0.75, 12600},
        {"BHARTIARTL", "Bharti Airtel",             "Telecom",        1580, 0.23, 0.70,  5900},
        {"IDEA",       "Vodafone Idea",             "Telecom",           9, 0.55, 1.40, 57000},
        {"ITC",        "ITC Ltd",                   "FMCG",            435, 0.15, 0.50, 12500},
        {"HINDUNILVR", "Hindustan Unilever",        "FMCG",           2450, 0.16, 0.45,  2350},
        {"LT",         "Larsen & Toubro",           "Infrastructure", 3550, 0.24, 1.05,  1380},
        {"MARUTI",     "Maruti Suzuki",             "Auto",          12500, 0.27, 0.90,   315},
        {"TATAMOTORS", "Tata Motors",               "Auto",            985, 0.34, 1.25,  3680},
        {"SUNPHARMA",  "Sun Pharmaceutical",        "Pharma",         1750, 0.21, 0.60,  2390},
        {"CIPLA",      "Cipla",                     "Pharma",         1520, 0.20, 0.55,  2420},
        {"TATASTEEL",  "Tata Steel",                "Metals",          145, 0.32, 1.30, 12400},
        {"HINDALCO",   "Hindalco Industries",       "Metals",          650, 0.33, 1.20,  2240},
        {"WIPRO",      "Wipro",                     "IT",              560, 0.26, 0.85, 10400},
    };

    public void seed() throws Exception {
        // 1. Schema (idempotent)
        String schema = new String(java.nio.file.Files.readAllBytes(
                java.nio.file.Path.of(getClass().getResource("/schema.sql").toURI())),
                java.nio.charset.StandardCharsets.UTF_8);
        for (String stmt : schema.split(";")) {
            String s = stmt.trim();
            if (!s.isEmpty()) {
                try {
                    jdbc.update(s);
                } catch (Exception e) {
                    System.err.println("[SEEDER] schema statement failed: "
                            + s.substring(0, Math.min(60, s.length()))
                            + " ... : " + e.getMessage());
                }
            }
        }

        // 2. Users (only if missing)
        if (userDao.findByUsername("admin") == null) {
            UserDao.UserRow admin = new UserDao.UserRow();
            admin.username = "admin";
            admin.passwordHash = PasswordHasher.hash("admin123");
            admin.fullName = "Platform Administrator";
            admin.email = "admin@tradesense.local";
            admin.role = "ADMIN";
            admin.cashBalance = 1_000_000;
            userDao.insert(admin);
        }
        if (userDao.findByUsername("demo") == null) {
            UserDao.UserRow demo = new UserDao.UserRow();
            demo.username = "demo";
            demo.passwordHash = PasswordHasher.hash("demo123");
            demo.fullName = "Demo Trader";
            demo.email = "demo@tradesense.local";
            demo.role = "TRADER";
            demo.cashBalance = 1_000_000;
            demo.lastLoginAt = null;
            userDao.insert(demo);
        }

        // 3. Stocks + REAL history from Yahoo (fallback: synthetic)
        Map<String, Long> expectedShares = new HashMap<>();
        for (Object[] row : UNIVERSE) {
            expectedShares.put((String) row[0], (long) (((Number) row[6]).doubleValue() * 1_000_000L));
        }

        if (stockDao.findAll().isEmpty()) {
            com.tradesense.market.YahooFeedService feed = new com.tradesense.market.YahooFeedService();
            List<Stock> stocks = new ArrayList<>();
            for (Object[] row : UNIVERSE) {
                Stock s = new Stock((String) row[0], (String) row[1], (String) row[2],
                        ((Number) row[3]).doubleValue(), ((Number) row[4]).doubleValue(),
                        ((Number) row[5]).doubleValue(),
                        (long) (((Number) row[6]).doubleValue() * 1_000_000L));
                stocks.add(s);
            }
            int realCount = 0;
            for (Stock s : stocks) {
                List<Candle> hist = null;
                try {
                    hist = feed.fetchDailyHistory(s.getSymbol(), "1y");
                } catch (Exception ignored) {
                }
                if (hist != null && hist.size() > 30) {
                    Candle last = hist.get(hist.size() - 1);
                    s.setReferencePrice(last.getClose());
                    s.setPrevClose(last.getClose());
                    candleDao.insertBatch(hist);
                    realCount++;
                } else {
                    Random rng = new Random(42L + s.getSymbol().hashCode());
                    Map<String, List<Candle>> syn = generateHistory(List.of(s), rng);
                    List<Candle> h = syn.get(s.getSymbol());
                    if (h != null && !h.isEmpty()) {
                        double lastClose = h.get(h.size() - 1).getClose();
                        s.setReferencePrice(lastClose);
                        s.setPrevClose(lastClose);
                        candleDao.insertBatch(h);
                    }
                }
                stockDao.insert(s);
                engine.addStock(s);
            }
            System.out.println("[SEEDER] real Yahoo history loaded for " + realCount
                    + "/" + stocks.size() + " stocks");
        } else {
            for (Stock s : stockDao.findAll()) {
                Long expected = expectedShares.get(s.getSymbol());
                if (expected != null && s.getSharesOutstanding() < expected / 10) {
                    s.setSharesOutstanding(expected);
                    jdbc.update("UPDATE stocks SET shares_outstanding = ? WHERE symbol = ?",
                            expected, s.getSymbol());
                }
                engine.addStock(s);
            }
        }

        // 4. Seed starter watchlist & initial equity point for demo user if empty
        UserDao.UserRow demo = userDao.findByUsername("demo");
        if (demo != null) {
            Integer wlCount = jdbc.queryForObject(
                    "SELECT COUNT(*) FROM watchlist WHERE user_id = ?", Integer.class, demo.id);
            if (wlCount != null && wlCount == 0) {
                for (String sym : new String[]{"TCS", "INFY", "RELIANCE", "HDFCBANK"}) {
                    jdbc.update("MERGE INTO watchlist (user_id, symbol) KEY(user_id, symbol) VALUES (?,?)",
                            demo.id, sym);
                }
            }
            Integer eqCount = jdbc.queryForObject(
                    "SELECT COUNT(*) FROM equity_curve WHERE user_id = ?", Integer.class, demo.id);
            if (eqCount != null && eqCount == 0) {
                jdbc.update("MERGE INTO equity_curve (user_id, ts, equity) KEY(user_id, ts) VALUES (?,?,?)",
                        demo.id, new java.sql.Timestamp(System.currentTimeMillis() - 60_000L), demo.cashBalance);
            }
        }
    }

    /**
     * 180 days of OHLCV per stock using a market+sector factor model.
     */
    private Map<String, List<Candle>> generateHistory(List<Stock> stocks, Random rng) {
        Map<String, List<Candle>> out = new HashMap<>();
        Map<String, double[]> pricePaths = new HashMap<>();
        Map<String, List<Candle>> holder = new HashMap<>();

        int days = 180;
        double marketDrift = 0.0004;
        double marketVol = 0.011;

        for (Stock s : stocks) {
            pricePaths.put(s.getSymbol(), new double[]{s.getReferencePrice(),
                    s.getReferencePrice(), s.getReferencePrice()});
            holder.put(s.getSymbol(), new ArrayList<>());
        }

        LocalDateTime start = LocalDateTime.now().minusDays(days).withHour(15).withMinute(30).withSecond(0).withNano(0);
        for (int d = 0; d < days; d++) {
            double rM = marketDrift + marketVol * rng.nextGaussian();
            Map<String, Double> daySector = new HashMap<>();
            for (Stock s : stocks) {
                daySector.computeIfAbsent(s.getSector(), k -> 0.7 * marketVol * rng.nextGaussian());
            }
            for (Stock s : stocks) {
                double[] path = pricePaths.get(s.getSymbol());
                double prevClose = path[0];
                double idio = s.getVolatility() / Math.sqrt(252.0) * rng.nextGaussian();
                double r = s.getBeta() * rM + 0.6 * daySector.get(s.getSector()) + idio;
                double open = prevClose * (1 + 0.1 * r * rng.nextGaussian());
                double close = Math.max(1, prevClose * Math.exp(r));
                double high = Math.max(open, close) * (1 + Math.abs(r) * 0.3 * rng.nextDouble());
                double low = Math.min(open, close) * (1 - Math.abs(r) * 0.3 * rng.nextDouble());
                long volume = (long) Math.max(10_000, s.getSharesOutstanding() / 5_000.0
                        * (0.5 + rng.nextDouble() * 1.5) * (1 + Math.abs(r) * 20));
                Candle c = new Candle(s.getSymbol(), "1d", start.plusDays(d),
                        round2(open), round2(high), round2(low), round2(close), volume);
                holder.get(s.getSymbol()).add(c);
                path[0] = close;
            }
        }
        out.putAll(holder);
        return out;
    }

    private static double round2(double x) {
        return Math.round(x * 100.0) / 100.0;
    }
}
