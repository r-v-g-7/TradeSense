package com.tradesense.ta;

import com.tradesense.model.Candle;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Aggregates the indicator suite over a price series and produces a
 * weighted composite signal: STRONG_BUY / BUY / NEUTRAL / SELL / STRONG_SELL,
 * with per-indicator votes exposed for the UI breakdown table.
 *
 * Vote weights: trend-following (MACD, SMA cross) 30%, momentum (RSI,
 * Stochastic) 30%, mean-reversion (Bollinger) 15%, volume confirmation
 * (OBV slope) 15%, VWAP position 10%.
 */
public class TechnicalAnalysisService {

    public static class IndicatorReading {
        public String name;
        public String value;
        public String vote;      // BUY / SELL / NEUTRAL
        public double weight;
        public String note;

        public IndicatorReading(String name, String value, String vote, double weight, String note) {
            this.name = name;
            this.value = value;
            this.vote = vote;
            this.weight = weight;
            this.note = note;
        }

        public String getName() { return name; }
        public String getValue() { return value; }
        public String getVote() { return vote; }
        public double getWeight() { return weight; }
        public String getNote() { return note; }
    }

    public static class AnalysisResult {
        public String symbol;
        public String compositeSignal;    // STRONG_BUY..STRONG_SELL
        public double score;              // -100..100
        public List<IndicatorReading> readings = new ArrayList<>();
        public double lastClose;
        public int barsAnalyzed;

        public String getSymbol() { return symbol; }
        public String getCompositeSignal() { return compositeSignal; }
        public double getScore() { return score; }
        public List<IndicatorReading> getReadings() { return readings; }
        public double getLastClose() { return lastClose; }
        public int getBarsAnalyzed() { return barsAnalyzed; }
    }

    private static final int FAST = 12, SLOW = 26, SIG = 9;
    private static final int RSI_P = 14, BB_P = 20, STOCH_K = 14, STOCH_D = 3, ATR_P = 14;

    public AnalysisResult analyze(String symbol, List<Candle> candles) {
        AnalysisResult r = new AnalysisResult();
        r.symbol = symbol;
        if (candles == null || candles.isEmpty()) {
            r.compositeSignal = "NEUTRAL";
            r.score = 0;
            return r;
        }

        // newest last
        List<Candle> asc = new ArrayList<>(candles);
        r.barsAnalyzed = asc.size();
        r.lastClose = asc.get(asc.size() - 1).getClose();

        Sma sma20 = new Sma(BB_P);
        Sma sma50 = new Sma(50);
        Ema ema12 = new Ema(FAST);
        Ema ema26 = new Ema(SLOW);
        Macd macd = new Macd(FAST, SLOW, SIG);
        Rsi rsi = new Rsi(RSI_P);
        Bollinger bb = new Bollinger(BB_P, 2.0);
        Atr atr = new Atr(ATR_P);
        Stochastic stoch = new Stochastic(STOCH_K, STOCH_D);
        Obv obv = new Obv();
        Vwap vwap = new Vwap();

        double lastSma20 = Double.NaN, lastSma50 = Double.NaN;
        double[] lastMacd = {Double.NaN, Double.NaN, Double.NaN};
        double lastRsi = Double.NaN;
        double[] lastBb = {Double.NaN, Double.NaN, Double.NaN};
        double lastAtr = Double.NaN;
        double[] lastStoch = {Double.NaN, Double.NaN};
        double obvPrev = Double.NaN, obvNow = Double.NaN;
        double lastVwap = Double.NaN;
        double cumVol = 0;
        double vol5 = 0, vol20 = 0;
        int volCount = 0;
        int dCount = 0;

        for (Candle c : asc) {
            lastSma20 = pushOrKeep(sma20, c.getClose(), lastSma20);
            lastSma50 = pushOrKeep(sma50, c.getClose(), lastSma50);
            ema12.push(c.getClose());
            ema26.push(c.getClose());
            lastMacd = macd.push(c.getClose());
            lastRsi = rsi.push(c.getClose());
            lastBb = bb.push(c.getClose());
            lastAtr = atr.push(c.getHigh(), c.getLow(), c.getClose());
            lastStoch = stoch.push(c.getHigh(), c.getLow(), c.getClose());
            obvPrev = obvNow;
            obvNow = obv.push(c.getClose(), c.getVolume());
            lastVwap = vwap.push(c.getHigh(), c.getLow(), c.getClose(), c.getVolume());
            cumVol += c.getVolume();
            // rolling volume averages: last 5 bars vs prior 20
            if (volCount < 5) vol5 += c.getVolume();
            if (volCount >= 5 && volCount < 25) vol20 += c.getVolume();
            volCount++;
        }

        // ---- per-indicator votes ----
        List<IndicatorReading> rd = r.readings;

        // 1. SMA20 vs SMA50 crossover (trend) - weight 0.20
        if (!Double.isNaN(lastSma20) && !Double.isNaN(lastSma50)) {
            String vote = lastSma20 > lastSma50 ? "BUY" : (lastSma20 < lastSma50 ? "SELL" : "NEUTRAL");
            rd.add(new IndicatorReading("SMA 20/50 Cross", fmt(lastSma20) + " vs " + fmt(lastSma50),
                    vote, 0.20,
                    vote.equals("BUY") ? "Fast average above slow: uptrend" :
                            "Fast average below slow: downtrend"));
        }

        // 2. MACD histogram (trend momentum) - weight 0.10
        if (!Double.isNaN(lastMacd[2])) {
            String vote = lastMacd[2] > 0 ? "BUY" : "SELL";
            rd.add(new IndicatorReading("MACD (12,26,9)", "hist " + fmt(lastMacd[2]),
                    vote, 0.10,
                    lastMacd[2] > 0 ? "MACD above signal line" : "MACD below signal line"));
        }

        // 3. RSI (momentum) - weight 0.15
        if (!Double.isNaN(lastRsi)) {
            String vote = lastRsi < 30 ? "BUY" : (lastRsi > 70 ? "SELL" : "NEUTRAL");
            rd.add(new IndicatorReading("RSI (14)", fmt(lastRsi),
                    vote, 0.15,
                    lastRsi < 30 ? "Oversold zone" : lastRsi > 70 ? "Overbought zone"
                            : "Mid-range"));
        }

        // 2nd trend check: price vs SMA20
        if (!Double.isNaN(lastSma20)) {
            String vote = r.lastClose > lastSma20 ? "BUY" : "SELL";
            rd.add(new IndicatorReading("Price vs SMA 20", fmt(r.lastClose) + " vs " + fmt(lastSma20),
                    vote, 0.10,
                    r.lastClose > lastSma20 ? "Trading above 20-day average" :
                            "Trading below 20-day average"));
        }

        // 4. Bollinger position (mean reversion) - weight 0.15
        if (!Double.isNaN(lastBb[0])) {
            double pos = (lastBb[1] - lastBb[2]) == 0 ? 0.5 :
                    (r.lastClose - lastBb[2]) / (lastBb[1] - lastBb[2]);
            String vote = pos < 0.1 ? "BUY" : (pos > 0.9 ? "SELL" : "NEUTRAL");
            rd.add(new IndicatorReading("Bollinger %B", fmt(pos * 100) + "%",
                    vote, 0.15,
                    pos < 0.1 ? "At lower band: stretched down" :
                            pos > 0.9 ? "At upper band: stretched up" : "Mid-band"));
        }

        // 5. Stochastic (momentum) - weight 0.15
        if (!Double.isNaN(lastStoch[0])) {
            String vote = lastStoch[0] < 20 ? "BUY" : (lastStoch[0] > 80 ? "SELL" : "NEUTRAL");
            rd.add(new IndicatorReading("Stochastic %K(14)", fmt(lastStoch[0]),
                    vote, 0.15,
                    lastStoch[0] < 20 ? "Oversold" : lastStoch[0] > 80 ? "Overbought" : "Mid"));
        }

        // 6. OBV slope (volume confirmation) - weight 0.10
        if (!Double.isNaN(obvPrev) && obvPrev != 0) {
            double obvPct = (obvNow - obvPrev) / Math.abs(obvPrev);
            String vote = obvPct > 0.005 ? "BUY" : (obvPct < -0.005 ? "NEUTRAL" : "NEUTRAL");
            if (obvPct < -0.005) vote = "SELL";
            rd.add(new IndicatorReading("OBV Trend", obvPct > 0 ? "Rising" : obvPct < 0 ? "Falling" : "Flat",
                    vote, 0.10,
                    "Cumulative volume flow " + (obvPct >= 0 ? "into" : "out of") + " the stock"));
        }

        // 7. VWAP position - weight 0.05
        if (!Double.isNaN(lastVwap)) {
            String vote = r.lastClose > lastVwap ? "BUY" : "SELL";
            rd.add(new IndicatorReading("VWAP", fmt(lastVwap),
                    vote, 0.05,
                    r.lastClose > lastVwap ? "Above volume-weighted average" :
                            "Below volume-weighted average"));
        }

        // 8. ATR (volatility, informational only) - weight 0
        if (!Double.isNaN(lastAtr)) {
            rd.add(new IndicatorReading("ATR (14)", fmt(lastAtr),
                    "NEUTRAL", 0.0,
                    "Daily range ≈ " + fmt(lastAtr) + " (" + fmt(lastAtr / r.lastClose * 100)
                            + "% of price)"));
        }

        // ---- composite score ----
        double score = 0;
        for (IndicatorReading x : rd) {
            if ("BUY".equals(x.vote)) score += 100 * x.weight;
            else if ("SELL".equals(x.vote)) score -= 100 * x.weight;
        }
        r.score = Math.round(score * 10) / 10.0;
        r.compositeSignal = score >= 50 ? "STRONG_BUY" :
                score >= 15 ? "BUY" :
                        score <= -50 ? "STRONG_SELL" :
                                score <= -15 ? "SELL" : "NEUTRAL";

        return r;
    }

    private static double pushOrKeep(Sma s, double v, double keep) {
        double out = s.push(v);
        return Double.isNaN(out) ? keep : out;
    }

    private static String fmt(double x) {
        if (Double.isNaN(x)) return "-";
        return String.format("%.2f", x);
    }
}
