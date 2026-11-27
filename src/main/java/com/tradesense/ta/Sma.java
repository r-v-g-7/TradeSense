package com.tradesense.ta;

import java.util.ArrayDeque;
import java.util.Deque;

/** Streaming arithmetic moving average. */
public class Sma {
    private final int period;
    private final Deque<Double> window = new ArrayDeque<>();
    private double sum = 0;

    public Sma(int period) {
        if (period < 1) throw new IllegalArgumentException("period must be >= 1");
        this.period = period;
    }

    /** Push a value, return the current SMA (NaN until the window is full). */
    public double push(double v) {
        window.addLast(v);
        sum += v;
        if (window.size() > period) {
            sum -= window.removeFirst();
        }
        return window.size() == period ? sum / period : Double.NaN;
    }

    public boolean ready() { return window.size() == period; }
    public int getPeriod() { return period; }
}
