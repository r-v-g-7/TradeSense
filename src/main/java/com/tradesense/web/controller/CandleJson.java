package com.tradesense.web.controller;

import com.tradesense.model.Candle;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Chart-ready JSON for TradingView Lightweight Charts v4.
 *
 * dailyJson:    time = "YYYY-MM-DD" ISO business day string (sorted & deduplicated)
 * intradayJson: time = epoch SECONDS (sorted & deduplicated)
 *
 * Both emit: [{time, open, high, low, close, volume}]
 */
public final class CandleJson {

    private static final ZoneId IST = ZoneId.of("Asia/Kolkata");

    private CandleJson() {}

    /** Daily bars: ISO YYYY-MM-DD business day strings, sorted strictly ascending. */
    public static String dailyJson(List<Candle> candles) {
        if (candles == null || candles.isEmpty()) return "[]";
        Map<LocalDate, Candle> byDay = new TreeMap<>();
        for (Candle c : candles) {
            if (c == null || c.getTs() == null) continue;
            byDay.put(c.getTs().toLocalDate(), c);
        }
        StringBuilder sb = new StringBuilder(85 * byDay.size() + 2);
        sb.append('[');
        boolean first = true;
        for (Map.Entry<LocalDate, Candle> e : byDay.entrySet()) {
            Candle c = e.getValue();
            if (!first) sb.append(',');
            first = false;
            sb.append("{\"time\":\"").append(e.getKey().toString()).append('"')
              .append(",\"open\":").append(c.getOpen())
              .append(",\"high\":").append(c.getHigh())
              .append(",\"low\":").append(c.getLow())
              .append(",\"close\":").append(c.getClose())
              .append(",\"volume\":").append(c.getVolume())
              .append('}');
        }
        sb.append(']');
        return sb.toString();
    }

    /** Intraday bars: epoch seconds for a live intraday axis, sorted strictly ascending. */
    public static String intradayJson(List<Candle> candles) {
        if (candles == null || candles.isEmpty()) return "[]";
        Map<Long, Candle> bySec = new TreeMap<>();
        for (Candle c : candles) {
            if (c == null || c.getTs() == null) continue;
            long sec = c.getTs().atZone(IST).toEpochSecond();
            bySec.put(sec, c);
        }
        StringBuilder sb = new StringBuilder(85 * bySec.size() + 2);
        sb.append('[');
        boolean first = true;
        for (Map.Entry<Long, Candle> e : bySec.entrySet()) {
            Candle c = e.getValue();
            if (!first) sb.append(',');
            first = false;
            sb.append("{\"time\":").append(e.getKey())
              .append(",\"open\":").append(c.getOpen())
              .append(",\"high\":").append(c.getHigh())
              .append(",\"low\":").append(c.getLow())
              .append(",\"close\":").append(c.getClose())
              .append(",\"volume\":").append(c.getVolume())
              .append('}');
        }
        sb.append(']');
        return sb.toString();
    }
}
