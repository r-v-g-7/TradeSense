package com.tradesense.ta;

/** Streaming exponential moving average with a seed from the first value. */
public class Ema {
    private final int period;
    private final double alpha;
    private Double ema;

    public Ema(int period) {
        if (period < 1) throw new IllegalArgumentException("period must be >= 1");
        this.period = period;
        this.alpha = 2.0 / (period + 1);
    }

    public double push(double v) {
        if (ema == null) {
            ema = v;
        } else {
            ema = alpha * v + (1 - alpha) * ema;
        }
        return ema;
    }

    public boolean ready() { return ema != null; }
    public int getPeriod() { return period; }
    public double value() { return ema == null ? Double.NaN : ema; }
}
