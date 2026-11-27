package com.tradesense.model;

import java.time.LocalDateTime;

/** An OHLCV bar. Used for both daily backfill candles and live 1-minute candles. */
public class Candle {
    private String symbol;
    private String interval;   // "1m" or "1d"
    private LocalDateTime ts;
    private double open;
    private double high;
    private double low;
    private double close;
    private long volume;

    public Candle() {}

    public Candle(String symbol, String interval, LocalDateTime ts, double open, double high,
                  double low, double close, long volume) {
        this.symbol = symbol;
        this.interval = interval;
        this.ts = ts;
        this.open = open;
        this.high = high;
        this.low = low;
        this.close = close;
        this.volume = volume;
    }

    public String getSymbol() { return symbol; }
    public void setSymbol(String symbol) { this.symbol = symbol; }
    public String getInterval() { return interval; }
    public void setInterval(String interval) { this.interval = interval; }
    public LocalDateTime getTs() { return ts; }
    public void setTs(LocalDateTime ts) { this.ts = ts; }
    public double getOpen() { return open; }
    public void setOpen(double open) { this.open = open; }
    public double getHigh() { return high; }
    public void setHigh(double high) { this.high = high; }
    public double getLow() { return low; }
    public void setLow(double low) { this.low = low; }
    public double getClose() { return close; }
    public void setClose(double close) { this.close = close; }
    public long getVolume() { return volume; }
    public void setVolume(long volume) { this.volume = volume; }
}
