package com.tradesense.ta;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Stochastic %K/%D oscillator.
 * %K = (close - lowestLow(n)) / (highestHigh(n) - lowestLow(n)) * 100
 * %D = SMA(3) of %K. Slowed once with %K smoothing for realism.
 */
public class Stochastic {
    private final int kPeriod;
    private final int dPeriod;
    private final Deque<double[]> window = new ArrayDeque<>(); // {high, low, close}
    private final Deque<Double> kHistory = new ArrayDeque<>();
    private int dCount;

    public Stochastic(int kPeriod, int dPeriod) {
        this.kPeriod = kPeriod;
        this.dPeriod = dPeriod;
    }

    /** Feed one bar; returns {%K, %D} or NaNs while warming up. */
    public double[] push(double high, double low, double close) {
        window.addLast(new double[]{high, low, close});
        if (window.size() > kPeriod) window.removeFirst();
        if (window.size() < kPeriod) return new double[]{Double.NaN, Double.NaN};
        double hh = Double.NEGATIVE_INFINITY, ll = Double.POSITIVE_INFINITY;
        for (double[] b : window) {
            hh = Math.max(hh, b[0]);
            ll = Math.min(ll, b[1]);
        }
        double k = hh == ll ? 50 : (close - ll) / (hh - ll) * 100;
        kHistory.addLast(k);
        if (kHistory.size() > 3) kHistory.removeFirst();
        double d = 0;
        for (double x : kHistory) d += x;
        d /= kHistory.size();
        dCount++;
        return new double[]{k, d};
    }

    public int getdPeriod() { return dPeriod; }
    public int getdCount() { return dCount; }
}
