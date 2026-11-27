package com.tradesense.market;

import com.tradesense.model.Candle;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Server-side cache of today's intraday 5-minute bars per symbol.
 * Yahoo is polled once per symbol per minute; every browser client
 * reads from this cache, so 50 open tabs still cost one feed.
 */
@Service
public class IntradayCache {

    private final YahooFeedService yahoo = new YahooFeedService();
    private final Map<String, List<Candle>> cache = new ConcurrentHashMap<>();
    private final Map<String, Long> lastFetch = new ConcurrentHashMap<>();
    private static final long REFRESH_MS = 60_000;

    /** Today's bars for a symbol; refreshes from Yahoo at most once a minute. */
    public List<Candle> get(String symbol) {
        Long last = lastFetch.get(symbol);
        if (last == null || System.currentTimeMillis() - last > REFRESH_MS) {
            try {
                List<Candle> fresh = yahoo.fetchIntraday(symbol);
                if (fresh != null && !fresh.isEmpty()) {
                    cache.put(symbol, fresh);
                }
                lastFetch.put(symbol, System.currentTimeMillis());
            } catch (Exception ignored) {
            }
        }
        List<Candle> bars = cache.get(symbol);
        return bars == null ? new ArrayList<>() : bars;
    }

    /** Background refresh for the whole universe every minute. */
    @Scheduled(initialDelay = 20_000, fixedRate = 60_000)
    public void refreshAll() {
        for (String sym : cache.keySet()) {
            try {
                List<Candle> fresh = yahoo.fetchIntraday(sym);
                if (fresh != null && !fresh.isEmpty()) {
                    cache.put(sym, fresh);
                }
                lastFetch.put(sym, System.currentTimeMillis());
            } catch (Exception ignored) {
            }
        }
    }
}
