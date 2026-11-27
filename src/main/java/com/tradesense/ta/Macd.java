package com.tradesense.ta;

/**
 * MACD = EMA(12) - EMA(26); signal = EMA(9) of MACD; histogram = MACD - signal.
 * Streaming implementation over closing prices.
 */
public class Macd {
    private final Ema fast;
    private final Ema slow;
    private final Ema signal;
    private int slowSeen = 0;

    public Macd(int fastPeriod, int slowPeriod, int signalPeriod) {
        this.fast = new Ema(fastPeriod);
        this.slow = new Ema(slowPeriod);
        this.signal = new Ema(signalPeriod);
    }

    /** Feed a close, get {macd, signal, histogram}; NaNs while warming up. */
    public double[] push(double close) {
        double f = fast.push(close);
        double s = slow.push(close);
        slowSeen++;
        if (slowSeen < slow.getPeriod()) {
            return new double[]{Double.NaN, Double.NaN, Double.NaN};
        }
        double macd = f - s;
        double sig = signal.push(macd);
        return new double[]{macd, sig, macd - sig};
    }
}
