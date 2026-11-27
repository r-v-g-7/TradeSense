package com.tradesense.model;

import java.time.LocalDateTime;

/**
 * An order in the system. Lifecycle:
 * PENDING -> OPEN -> (PARTIAL?) -> FILLED / CANCELLED / REJECTED / EXPIRED
 *
 * Optimistic locking: the version column is incremented on every state change;
 * an UPDATE only succeeds when the version the client saw still matches.
 */
public class Order {
    public enum Type { MARKET, LIMIT, STOP, STOP_LIMIT, TRAILING_STOP }
    public enum Side { BUY, SELL }
    public enum Tif { DAY, GTC }
    public enum Status { PENDING, OPEN, PARTIALLY_FILLED, FILLED, CANCELLED, REJECTED, EXPIRED }

    private long id;
    private long userId;
    private String symbol;
    private Type type;
    private Side side;
    private int quantity;
    private int filledQty;
    private double limitPrice;      // 0 when not applicable
    private double stopPrice;       // 0 when not applicable
    private double trailPercent;    // trailing stop: distance as % from peak/trough
    private double trailRefPrice;   // running extreme used by trailing logic
    private Tif tif;
    private Status status;
    private int version;
    private LocalDateTime placedAt;
    private LocalDateTime updatedAt;

    public long getId() { return id; }
    public void setId(long id) { this.id = id; }
    public long getUserId() { return userId; }
    public void setUserId(long userId) { this.userId = userId; }
    public String getSymbol() { return symbol; }
    public void setSymbol(String symbol) { this.symbol = symbol; }
    public Type getType() { return type; }
    public void setType(Type type) { this.type = type; }
    public Side getSide() { return side; }
    public void setSide(Side side) { this.side = side; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
    public int getFilledQty() { return filledQty; }
    public void setFilledQty(int filledQty) { this.filledQty = filledQty; }
    public double getLimitPrice() { return limitPrice; }
    public void setLimitPrice(double limitPrice) { this.limitPrice = limitPrice; }
    public double getStopPrice() { return stopPrice; }
    public void setStopPrice(double stopPrice) { this.stopPrice = stopPrice; }
    public double getTrailPercent() { return trailPercent; }
    public void setTrailPercent(double trailPercent) { this.trailPercent = trailPercent; }
    public double getTrailRefPrice() { return trailRefPrice; }
    public void setTrailRefPrice(double trailRefPrice) { this.trailRefPrice = trailRefPrice; }
    public Tif getTif() { return tif; }
    public void setTif(Tif tif) { this.tif = tif; }
    public Status getStatus() { return status; }
    public void setStatus(Status status) { this.status = status; }
    public int getVersion() { return version; }
    public void setVersion(int version) { this.version = version; }
    public LocalDateTime getPlacedAt() { return placedAt; }
    public void setPlacedAt(LocalDateTime placedAt) { this.placedAt = placedAt; }
    public LocalDateTime getUpdatedAt() { return updatedAt; }
    public void setUpdatedAt(LocalDateTime updatedAt) { this.updatedAt = updatedAt; }

    public int getRemainingQty() { return quantity - filledQty; }
}
