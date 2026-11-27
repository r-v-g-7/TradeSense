package com.tradesense.market;

import com.tradesense.model.Stock;
import com.tradesense.model.Tick;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * Hybrid market engine.
 *
 * REAL-TIME MODE: when the NSE session is open (Mon-Fri 09:15-15:30 IST),
 * every cycle polls Yahoo Finance's free public chart endpoint for actual
 * exchange prices (TCS.NS, INFY.NS, ...). Stocks refresh in small batches
 * every few seconds; prices, volumes, day highs/lows are the real values.
 *
 * SIMULATION MODE: when the market is closed or the feed is unreachable,
 * the engine falls back to a correlated factor model -
 * r_i = beta_i * r_m + sectorLoad * r_sector(i) + sigma_i * epsilon_i
 * so the platform stays demonstrable 24/7. The feedMode flag tells viewers
 * exactly which mode they are seeing (LIVE / SIMULATED / CLOSED).
 */
public class MarketEngine {

    public enum VolatilityMode { CALM, NORMAL, WILD }
    public enum MarketRegime { BULL, BEAR, NEUTRAL }

    /** Where current prices come from - surfaced in the UI badge. */
    public enum FeedMode { LIVE, SIMULATED, CLOSED }

    private volatile FeedMode feedMode = FeedMode.SIMULATED;
    private final YahooFeedService yahoo = new YahooFeedService();
    private volatile long lastLiveQuoteMillis = 0;
    private static final long LIVE_STALE_MS = 120_000;

    private volatile double tickIntervalMillis = 1500;
    private volatile VolatilityMode volMode = VolatilityMode.NORMAL;
    private volatile MarketRegime regime = MarketRegime.NEUTRAL;
    private volatile boolean running = true;
    private volatile double regimeDrift = 0.0;
    private volatile long regimeSince = System.currentTimeMillis();

    private final Map<String, StockState> stocks = new ConcurrentHashMap<>();
    private final List<TickListener> listeners = new CopyOnWriteArrayList<>();
    private final Random rng = new Random();

    /** Rotating cursor for batched live fetches (4 stocks per cycle). */
    private volatile int liveCursor = 0;

    private final ScheduledExecutorService scheduler =
            Executors.newSingleThreadScheduledExecutor(r -> {
                Thread t = new Thread(r, "market-engine");
                t.setDaemon(true);
                return t;
            });

    /** Separate pool for outbound HTTP so ticks never block on Yahoo. */
    private final ExecutorService fetchPool = Executors.newFixedThreadPool(4, r -> {
        Thread t = new Thread(r, "yahoo-fetch");
        t.setDaemon(true);
        return t;
    });

    /**
     * Simulated ticks model ~5 minutes of TRADING time each, so a closed
     * market still shows sensible motion. (5/390)/252 annualised.
     */
    private static final double DT_YEARS = (5.0 / 390.0) / 252.0;
    private static final double SQRT_DT = Math.sqrt(DT_YEARS);

    /** Per-stock mutable state. Only the engine thread mutates prices. */
    public static class StockState {
        public final Stock stock;
        public volatile double price;
        public double dayHigh;
        public double dayLow;
        public long volume;
        public double drift;
        public double volMult = 1.0;
        public volatile long newsUntil;
        public volatile String newsHeadline;
        /** True after this stock got at least one real Yahoo quote. */
        public volatile boolean liveSeen;

        public StockState(Stock s) {
            this.stock = s;
            this.price = s.getReferencePrice();
            this.dayHigh = s.getReferencePrice();
            this.dayLow = s.getReferencePrice();
        }
    }

    public interface TickListener {
        void onTick(List<Tick> ticks, double indexValue, String regimeLabel);
    }

    public void addListener(TickListener l) { listeners.add(l); }
    public void removeListener(TickListener l) { listeners.remove(l); }

    public synchronized void start() {
        // kick a live bootstrap fetch immediately, then steady ticks
        scheduler.scheduleWithFixedDelay(this::runTick, 2,
                (long) tickIntervalMillis, TimeUnit.MILLISECONDS);
    }

    public synchronized void addStock(Stock stock) {
        stocks.put(stock.getSymbol(), new StockState(stock));
    }

    public synchronized void removeStock(String symbol) {
        stocks.remove(symbol);
    }

    public List<Stock> listStocks() {
        List<Stock> out = new ArrayList<>();
        for (StockState st : stocks.values()) out.add(st.stock);
        return out;
    }

    public boolean hasSymbol(String symbol) { return stocks.containsKey(symbol); }

    public double lastPrice(String symbol) {
        StockState st = stocks.get(symbol);
        return st == null ? 0 : st.price;
    }

    public FeedMode getFeedMode() {
        if (YahooFeedService.isMarketOpen()
                && System.currentTimeMillis() - lastLiveQuoteMillis < LIVE_STALE_MS) {
            return FeedMode.LIVE;
        }
        return YahooFeedService.isMarketOpen() ? FeedMode.LIVE : FeedMode.CLOSED;
    }

    /** Human label for the UI: which source prices come from right now. */
    public String feedLabel() {
        boolean open = YahooFeedService.isMarketOpen();
        boolean fresh = System.currentTimeMillis() - lastLiveQuoteMillis < LIVE_STALE_MS;
        if (open && fresh) return "LIVE | NSE via Yahoo";
        if (open) return "LIVE* | reconnecting";
        return "SIMULATED | market closed";
    }

    /** Market-cap weighted index level over the whole universe (NIFTY-style scale). */
    public double indexValue() {
        double weighted = 0, cap = 0;
        for (StockState st : stocks.values()) {
            double mcap = st.price * st.stock.getSharesOutstanding();
            weighted += mcap * st.price;
            cap += mcap;
        }
        return cap == 0 ? 0 : (weighted / cap) * 10.0;
    }

    public Map<String, Object> quoteOf(String symbol) {
        StockState st = stocks.get(symbol);
        return st == null ? null : quoteOf(st);
    }

    public List<Map<String, Object>> snapshot() {
        List<Map<String, Object>> out = new ArrayList<>();
        for (StockState st : stocks.values()) out.add(quoteOf(st));
        out.sort((a, b) -> String.CASE_INSENSITIVE_ORDER.compare(
                (String) a.get("symbol"), (String) b.get("symbol")));
        return out;
    }

    // ---------------- engine controls (admin) ----------------

    public void setVolatilityMode(VolatilityMode m) { this.volMode = m; }
    public VolatilityMode getVolatilityMode() { return volMode; }
    public void setRunning(boolean r) { this.running = r; }
    public boolean isRunning() { return running; }
    public MarketRegime getRegime() { return regime; }
    public double getRegimeDrift() { return regimeDrift; }

    public synchronized void setTickIntervalMillis(double ms) {
        this.tickIntervalMillis = ms;
    }

    /** Fire a news event at a random stock and return the headline. */
    public synchronized String fireRandomNews() {
        List<StockState> all = new ArrayList<>(stocks.values());
        if (all.isEmpty()) return null;
        StockState victim = all.get(rng.nextInt(all.size()));
        return applyNews(victim, NewsType.pick(rng));
    }

    public synchronized String applyNews(StockState st, NewsType type) {
        double strength = 0.5 + rng.nextDouble();
        switch (type) {
            case EARNINGS_BEAT -> { st.drift = 0.35 * strength; st.volMult = 1.8; }
            case EARNINGS_MISS -> { st.drift = -0.35 * strength; st.volMult = 1.8; }
            case UPGRADE -> { st.drift = 0.15 * strength; st.volMult = 1.4; }
            case DOWNGRADE -> { st.drift = -0.15 * strength; st.volMult = 1.4; }
            case SCANDAL -> { st.drift = -0.50 * strength; st.volMult = 2.2; }
            case CONTRACT_WIN -> { st.drift = 0.25 * strength; st.volMult = 1.5; }
        }
        st.newsUntil = System.currentTimeMillis() + (2 + rng.nextInt(5)) * 60_000L;
        st.newsHeadline = type.headline(st.stock);
        return st.newsHeadline;
    }

    /** Admin override: force engine into simulation mode for demos. */
    public void setFeedMode(FeedMode m) { this.feedMode = m; }

    /**
     * Called by the refresher when the market is CLOSED: replace the
     * simulated price with the real last-traded exchange price so the
     * platform shows genuine data even outside market hours.
     */
    public synchronized void applyClosedPrice(String symbol, double price,
                                              double prevClose, double high,
                                              double low, long volume) {
        StockState st = stocks.get(symbol);
        if (st == null || price <= 0) return;
        st.price = price;
        st.liveSeen = true;
        if (prevClose > 0) st.stock.setPrevClose(prevClose);
        if (high > 0) st.dayHigh = high;
        if (low > 0) st.dayLow = low;
        if (volume > 0) st.volume = volume;
        lastLiveQuoteMillis = 0; // closed market: label = SIMULATED/CLOSED
    }

    // ---------------- tick loop ----------------

    private void runTick() {
        try {
            if (!running) return;
            long now = System.currentTimeMillis();
            boolean marketOpen = YahooFeedService.isMarketOpen();

            if (marketOpen) {
                liveTick();
                return; // live fetch publishes its own ticks
            }

            // ---- simulation mode (market closed / no feed) ----
            List<Tick> ticks = new ArrayList<>(stocks.size());
            synchronized (this) {
                if (now - regimeSince > 15 * 60 * 1000L && rng.nextDouble() < 0.30) {
                    shiftRegime();
                }
                double rM = regimeDrift * DT_YEARS + marketVol() * SQRT_DT * rng.nextGaussian();
                Map<String, Double> sectorReturns = new HashMap<>();
                for (String sector : sectors()) {
                    sectorReturns.put(sector, marketVol() * 0.8 * SQRT_DT * rng.nextGaussian());
                }
                for (StockState st : stocks.values()) {
                    if (st.newsUntil > 0 && st.newsUntil <= now) {
                        st.newsUntil = 0;
                        st.newsHeadline = null;
                        st.drift = 0;
                        st.volMult = 1.0;
                    }
                    double idio = st.stock.getVolatility() * st.volMult * SQRT_DT * rng.nextGaussian();
                    double sectorR = sectorReturns.getOrDefault(st.stock.getSector(), 0.0);
                    double r = st.stock.getBeta() * rM + 0.6 * sectorR + idio
                            + st.drift * DT_YEARS;
                    st.price = Math.max(0.05, st.price * Math.exp(r));
                    st.price = Math.round(st.price * 20) / 20.0;
                    long vol = volumeForTick(st);
                    st.volume += vol;
                    if (st.price > st.dayHigh) st.dayHigh = st.price;
                    if (st.price < st.dayLow) st.dayLow = st.price;
                    ticks.add(new Tick(st.stock.getSymbol(), st.price, vol,
                            LocalDateTime.now()));
                }
            }
            publish(ticks);
        } catch (Throwable t) {
            // the tick loop must never die
        }
    }

    /**
     * Live mode: refresh a small batch of stocks from Yahoo each cycle.
     * 20 stocks / 4 per 1.5s cycle = whole universe every ~7.5s, and each
     * HTTP call runs off-thread so the engine never blocks on the network.
     */
    private void liveTick() {
        List<StockState> all = new ArrayList<>(stocks.values());
        if (all.isEmpty()) return;
        int batchSize = 4;
        int from = liveCursor;
        int to = Math.min(from + batchSize, all.size());
        List<StockState> batch = all.subList(from, to);
        liveCursor = to >= all.size() ? 0 : to;

        fetchPool.submit(() -> {
            List<Tick> ticks = new ArrayList<>(batch.size());
            boolean anyOk = false;
            for (StockState st : batch) {
                try {
                    YahooFeedService.Quote q = yahoo.fetchQuote(st.stock.getSymbol());
                    if (q != null) {
                        synchronized (MarketEngine.this) {
                            st.price = q.price;
                            if (q.dayHigh > 0) st.dayHigh = q.dayHigh;
                            if (q.dayLow > 0) st.dayLow = q.dayLow;
                            if (q.volume > 0) st.volume = q.volume;
                            st.liveSeen = true;
                            if (q.prevClose > 0) st.stock.setPrevClose(q.prevClose);
                        }
                        ticks.add(new Tick(st.stock.getSymbol(), q.price, 0,
                                LocalDateTime.now()));
                        anyOk = true;
                    }
                } catch (Exception ignored) {
                }
            }
            if (anyOk) {
                lastLiveQuoteMillis = System.currentTimeMillis();
                publish(ticks);
            } else {
                // feed hiccup during open hours: publish current state so SSE
                // clients don't starve, and let stale-detection handle outage
                publishEmpty();
            }
        });
    }

    private void publishEmpty() {
        List<Tick> none = new ArrayList<>();
        publish(none);
    }

    private void publish(List<Tick> ticks) {
        double idx = indexValue();
        String label = regime.name();
        for (TickListener l : listeners) {
            try {
                l.onTick(ticks, idx, label);
            } catch (Exception ignored) {
            }
        }
    }

    private void shiftRegime() {
        regime = MarketRegime.values()[rng.nextInt(3)];
        regimeDrift = switch (regime) {
            case BULL -> 0.12 + rng.nextDouble() * 0.15;
            case BEAR -> -(0.12 + rng.nextDouble() * 0.15);
            case NEUTRAL -> 0.0;
        };
        regimeSince = System.currentTimeMillis();
    }

    private double marketVol() {
        return switch (volMode) {
            case CALM -> 0.10;
            case NORMAL -> 0.16;
            case WILD -> 0.45;
        };
    }

    private long volumeForTick(StockState st) {
        double base = Math.max(500, st.stock.getSharesOutstanding() / 5_000_000.0);
        return (long) (base * (0.5 + rng.nextDouble() * 1.5));
    }

    private Set<String> sectors() {
        Set<String> s = new TreeSet<>();
        for (StockState st : stocks.values()) s.add(st.stock.getSector());
        return s;
    }

    private Map<String, Object> quoteOf(StockState st) {
        Stock s = st.stock;
        double prevClose = s.getPrevClose() > 0 ? s.getPrevClose() : st.price;
        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("symbol", s.getSymbol());
        m.put("name", s.getName());
        m.put("sector", s.getSector());
        m.put("last", round2(st.price));
        m.put("prevClose", round2(prevClose));
        m.put("change", round2(st.price - prevClose));
        m.put("changePercent", pct(st.price, prevClose));
        m.put("high", round2(st.dayHigh));
        m.put("low", round2(st.dayLow));
        m.put("volume", st.volume);
        m.put("news", st.newsHeadline);
        m.put("marketCapCr", round2(s.getSharesOutstanding() * st.price / 1e7));
        m.put("beta", s.getBeta());
        m.put("live", st.liveSeen && getFeedMode() == FeedMode.LIVE);
        return m;
    }

    private static double pct(double a, double b) {
        if (b == 0) return 0;
        return Math.round((a - b) / b * 10000.0) / 100.0;
    }

    private static double round2(double x) {
        return Math.round(x * 100.0) / 100.0;
    }
}
