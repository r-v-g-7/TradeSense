package com.tradesense.ta;

import java.util.ArrayDeque;
import java.util.Deque;

/** ATR (Average True Range) with Wilder smoothing, from H/L/C bars. */
public class Atr {
    private final int period;
    private final Deque<Double> trs = new ArrayDeque<>();
    private Double prevClose;
    private double atr = 0;
    private int count;

    public Atr(int period) {
        this.period = period;
    }

    /** Feed one bar; returns ATR or NaN while warming up. */
    public double push(double high, double low, double close) {
        double tr;
        if (prevClose == null) {
            tr = high - low;
        } else {
            tr = Math.max(high - low,
                    Math.max(Math.abs(high - prevClose), Math.abs(low - prevClose)));
        }
        prevClose = close;
        count++;
        if (count <= period) {
            atr += (tr - atr) / count;          // running mean over warm-up
            return count < period ? Double.NaN : atr;
        }
        atr = (atr * (period - 1) + tr) / period; // Wilder smoothing
        return atr;
    }
}
