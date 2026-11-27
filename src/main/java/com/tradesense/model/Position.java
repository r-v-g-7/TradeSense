package com.tradesense.model;

/** A user's aggregate position in one symbol (average-cost method). */
public class Position {
    private long userId;
    private String symbol;
    private int quantity;      // signed: negative if user is short
    private double avgCost;    // average cost per share
    private double realizedPnl;

    public Position() {}

    public Position(long userId, String symbol, int quantity, double avgCost, double realizedPnl) {
        this.userId = userId;
        this.symbol = symbol;
        this.quantity = quantity;
        this.avgCost = avgCost;
        this.realizedPnl = realizedPnl;
    }

    public long getUserId() { return userId; }
    public void setUserId(long userId) { this.userId = userId; }
    public String getSymbol() { return symbol; }
    public void setSymbol(String symbol) { this.symbol = symbol; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
    public double getAvgCost() { return avgCost; }
    public void setAvgCost(double avgCost) { this.avgCost = avgCost; }
    public double getRealizedPnl() { return realizedPnl; }
    public void setRealizedPnl(double realizedPnl) { this.realizedPnl = realizedPnl; }
}
