package com.tradesense.ta;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Bollinger Bands: middle = SMA(n), upper/lower = middle +/- k * stdev(n).
 * Uses the population standard deviation (classic Bollinger definition).
 */
public class Bollinger {
    private final int period;
    private final double k;
    private final Deque<Double> window = new ArrayDeque<>();
    private double sum = 0;
    private double sumSq = 0;

    public Bollinger(int period, double k) {
        this.period = period;
        this.k = k;
    }

    /** Returns {middle, upper, lower} or NaNs while warming up. */
    public double[] push(double v) {
        window.addLast(v);
        sum += v;
        sumSq += v * v;
        if (window.size() > period) {
            double old = window.removeFirst();
            sum -= old;
            sumSq -= old * old;
        }
        if (window.size() < period) {
            return new double[]{Double.NaN, Double.NaN, Double.NaN};
        }
        double mean = sum / period;
        double variance = Math.max(0, sumSq / period - mean * mean);
        double sd = Math.sqrt(variance);
        return new double[]{mean, mean + k * sd, mean - k * sd};
    }
}
