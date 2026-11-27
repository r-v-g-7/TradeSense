package com.tradesense.ta;

/**
 * RSI using Wilder's smoothing (the canonical method from J. Welles Wilder's
 * 1978 "New Concepts in Technical Trading Systems", not the naive SMA of
 * gains/losses that many toy implementations use).
 */
public class Rsi {
    private final int period;
    private Double prevClose;
    private double avgGain = 0;
    private double avgLoss = 0;
    private int count;

    public Rsi(int period) {
        if (period < 1) throw new IllegalArgumentException("period must be >= 1");
        this.period = period;
    }

    public double push(double close) {
        if (prevClose == null) {
            prevClose = close;
            return Double.NaN;
        }
        double change = close - prevClose;
        prevClose = close;
        double gain = Math.max(0, change);
        double loss = Math.max(0, -change);
        count++;
        if (count <= period) {
            // warm-up: simple average of the first `period` changes
            avgGain += (gain - avgGain) / count;
            avgLoss += (loss - avgLoss) / count;
        } else {
            avgGain = (avgGain * (period - 1) + gain) / period;
            avgLoss = (avgLoss * (period - 1) + loss) / period;
        }
        if (count < period) return Double.NaN;
        if (avgLoss == 0) return 100.0;
        double rs = avgGain / avgLoss;
        return 100 - 100 / (1 + rs);
    }

    public boolean ready() { return count >= period; }
}
