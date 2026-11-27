package com.tradesense.model;

import java.time.LocalDateTime;

/** A single price update produced by the market engine. Immutable. */
public class Tick {
    private final String symbol;
    private final double price;
    private final long volume;       // volume traded in this tick
    private final LocalDateTime time;

    public Tick(String symbol, double price, long volume, LocalDateTime time) {
        this.symbol = symbol;
        this.price = price;
        this.volume = volume;
        this.time = time;
    }

    public String getSymbol() { return symbol; }
    public double getPrice() { return price; }
    public long getVolume() { return volume; }
    public LocalDateTime getTime() { return time; }
}
