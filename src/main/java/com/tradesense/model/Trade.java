package com.tradesense.model;

import java.time.LocalDateTime;

/** An executed fill produced by the matching engine. */
public class Trade {
    private long id;
    private long orderId;
    private long userId;
    private String symbol;
    private Order.Side side;
    private int quantity;
    private double price;          // actual fill price incl. slippage
    private double commission;
    private LocalDateTime executedAt;

    public long getId() { return id; }
    public void setId(long id) { this.id = id; }
    public long getOrderId() { return orderId; }
    public void setOrderId(long orderId) { this.orderId = orderId; }
    public long getUserId() { return userId; }
    public void setUserId(long userId) { this.userId = userId; }
    public String getSymbol() { return symbol; }
    public void setSymbol(String symbol) { this.symbol = symbol; }
    public Order.Side getSide() { return side; }
    public void setSide(Order.Side side) { this.side = side; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
    public double getPrice() { return price; }
    public void setPrice(double price) { this.price = price; }
    public double getCommission() { return commission; }
    public void setCommission(double commission) { this.commission = commission; }
    public LocalDateTime getExecutedAt() { return executedAt; }
    public void setExecutedAt(LocalDateTime executedAt) { this.executedAt = executedAt; }

    public double getGrossValue() { return price * quantity; }
}
