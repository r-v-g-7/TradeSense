package com.tradesense.ta;

/** On-Balance Volume: cumulative volume signed by price direction. */
public class Obv {
    private double obv = 0;
    private Double prevClose;

    public double push(double close, long volume) {
        if (prevClose != null) {
            if (close > prevClose) obv += volume;
            else if (close < prevClose) obv -= volume;
        }
        prevClose = close;
        return obv;
    }
}
