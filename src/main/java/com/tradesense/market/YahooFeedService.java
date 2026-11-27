package com.tradesense.market;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;

/**
 * Free real-time NSE data via Yahoo Finance's public chart endpoint.
 * No API key, no registration - the same endpoint the Yahoo website uses.
 */
public class YahooFeedService {

    public static class Quote {
        public String symbol;
        public double price;
        public double prevClose;
        public double dayHigh;
        public double dayLow;
        public double open;
        public long volume;
        public String marketState; // "REGULAR" = live session
    }

    private static final String UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36";
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final ZoneId IST = ZoneId.of("Asia/Kolkata");

    /** Latest quote for an NSE symbol. Returns null on failure. */
    public Quote fetchQuote(String nseSymbol) {
        try {
            JsonNode meta = get("https://query1.finance.yahoo.com/v8/finance/chart/"
                    + nseSymbol + ".NS?range=1d&interval=1m").path("chart").path("result").get(0).path("meta");
            Quote q = new Quote();
            q.symbol = nseSymbol;
            q.price = meta.path("regularMarketPrice").asDouble(0);
            q.prevClose = meta.path("chartPreviousClose").asDouble(0);
            q.dayHigh = meta.path("regularMarketDayHigh").asDouble(0);
            q.dayLow = meta.path("regularMarketDayLow").asDouble(0);
            q.open = meta.path("regularMarketOpen").asDouble(0);
            q.volume = meta.path("regularMarketVolume").asLong(0);
            q.marketState = meta.path("marketState").asText("CLOSED");
            if (q.price <= 0) return null;
            return q;
        } catch (Exception e) {
            return null;
        }
    }

    /** Real daily OHLCV history for an NSE symbol (range like "1y"). */
    public List<com.tradesense.model.Candle> fetchDailyHistory(String nseSymbol, String range) {
        return fetchCandles(nseSymbol, range, "1d");
    }

    /** Today's intraday bars (5-minute) - the data a live chart runs on. */
    public List<com.tradesense.model.Candle> fetchIntraday(String nseSymbol) {
        return fetchCandles(nseSymbol, "1d", "5m");
    }

    /** Generic OHLCV series fetch (any Yahoo range/interval). */
    public List<com.tradesense.model.Candle> fetchCandles(String nseSymbol, String range, String interval) {
        List<com.tradesense.model.Candle> out = new ArrayList<>();
        try {
            JsonNode result = get("https://query1.finance.yahoo.com/v8/finance/chart/"
                    + nseSymbol + ".NS?range=" + range + "&interval=" + interval)
                    .path("chart").path("result").get(0);
            JsonNode ts = result.path("timestamp");
            JsonNode quote = result.path("indicators").path("quote").get(0);
            JsonNode o = quote.path("open"), h = quote.path("high"),
                    l = quote.path("low"), c = quote.path("close"), v = quote.path("volume");
            for (int i = 0; i < ts.size(); i++) {
                if (c.get(i).isNull()) continue;
                LocalDateTime t = LocalDateTime.ofInstant(
                        Instant.ofEpochSecond(ts.get(i).asLong()), IST);
                out.add(new com.tradesense.model.Candle(nseSymbol, interval, t,
                        o.get(i).asDouble(), h.get(i).asDouble(), l.get(i).asDouble(),
                        c.get(i).asDouble(), v.get(i).asLong()));
            }
        } catch (Exception ignored) {
        }
        return out;
    }

    /** NSE trading session: Mon-Fri 09:15-15:30 IST. */
    public static boolean isMarketOpen() {
        java.time.ZonedDateTime now = java.time.ZonedDateTime.now(IST);
        int day = now.getDayOfWeek().getValue();
        if (day == 6 || day == 7) return false;
        int mins = now.getHour() * 60 + now.getMinute();
        return mins >= 9 * 60 + 15 && mins <= 15 * 60 + 30;
    }

    private JsonNode get(String urlStr) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) new URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", UA);
        conn.setConnectTimeout(8000);
        conn.setReadTimeout(8000);
        try (InputStream in = conn.getInputStream()) {
            return MAPPER.readTree(in);
        } finally {
            conn.disconnect();
        }
    }
}
