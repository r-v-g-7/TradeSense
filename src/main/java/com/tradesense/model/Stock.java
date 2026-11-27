package com.tradesense.model;

/** A listed security traded on the platform. */
public class Stock {
    private String symbol;
    private String name;
    private String sector;
    private double referencePrice; // price the simulation is anchored around
    private double volatility;      // annualised sigma used by the GBM engine
    private double beta;            // sensitivity to the market factor
    private double lastPrice;
    private double prevClose;
    private double openPrice;
    private double dayHigh;
    private double dayLow;
    private long volume;
    private long sharesOutstanding; // in units, used for index weights
    private boolean active;

    public Stock() {}

    public Stock(String symbol, String name, String sector, double referencePrice,
                 double volatility, double beta, long sharesOutstanding) {
        this.symbol = symbol;
        this.name = name;
        this.sector = sector;
        this.referencePrice = referencePrice;
        this.volatility = volatility;
        this.beta = beta;
        this.sharesOutstanding = sharesOutstanding;
        this.active = true;
    }

    public String getSymbol() { return symbol; }
    public void setSymbol(String symbol) { this.symbol = symbol; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getSector() { return sector; }
    public void setSector(String sector) { this.sector = sector; }
    public double getReferencePrice() { return referencePrice; }
    public void setReferencePrice(double referencePrice) { this.referencePrice = referencePrice; }
    public double getVolatility() { return volatility; }
    public void setVolatility(double volatility) { this.volatility = volatility; }
    public double getBeta() { return beta; }
    public void setBeta(double beta) { this.beta = beta; }
    public double getLastPrice() { return lastPrice; }
    public void setLastPrice(double lastPrice) { this.lastPrice = lastPrice; }
    public double getPrevClose() { return prevClose; }
    public void setPrevClose(double prevClose) { this.prevClose = prevClose; }
    public double getOpenPrice() { return openPrice; }
    public void setOpenPrice(double openPrice) { this.openPrice = openPrice; }
    public double getDayHigh() { return dayHigh; }
    public void setDayHigh(double dayHigh) { this.dayHigh = dayHigh; }
    public double getDayLow() { return dayLow; }
    public void setDayLow(double dayLow) { this.dayLow = dayLow; }
    public long getVolume() { return volume; }
    public void setVolume(long volume) { this.volume = volume; }
    public long getSharesOutstanding() { return sharesOutstanding; }
    public void setSharesOutstanding(long sharesOutstanding) { this.sharesOutstanding = sharesOutstanding; }
    public boolean isActive() { return active; }
    public void setActive(boolean active) { this.active = active; }

    /** Percentage change vs previous close, rounded to 2 dp. */
    public double getChangePercent() {
        if (prevClose <= 0) return 0;
        return Math.round((lastPrice - prevClose) / prevClose * 10000.0) / 100.0;
    }

    public double getMarketCapCr() { // in crores, for index weighting + dashboard
        return lastPrice * sharesOutstanding / 1e7;
    }
}
