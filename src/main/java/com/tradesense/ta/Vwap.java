package com.tradesense.ta;

/**
 * VWAP (Volume Weighted Average Price) over the session so far:
 * cumulative(typical price * volume) / cumulative(volume).
 */
public class Vwap {
    private double cumPv = 0;
    private double cumVol = 0;

    public double push(double high, double low, double close, long volume) {
        double typical = (high + low + close) / 3.0;
        cumPv += typical * volume;
        cumVol += volume;
        return cumVol == 0 ? close : cumPv / cumVol;
    }
}
