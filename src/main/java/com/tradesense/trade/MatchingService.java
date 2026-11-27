package com.tradesense.trade;

import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.OrderDao;
import com.tradesense.dao.spring.PositionDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.model.Order;
import com.tradesense.model.Position;
import com.tradesense.model.Tick;
import com.tradesense.model.Trade;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

/**
 * The heart of the trading platform.
 *
 * Runs on every engine tick and processes open orders against live prices:
 *  - MARKET orders fill immediately at last price +/- slippage
 *  - LIMIT orders fill when the market crosses the limit
 *  - STOP / STOP_LIMIT arm at the stop price and convert at trigger
 *  - TRAILING_STOP ratchets with price extremes and exits on reversal
 *
 * Money/position updates use the average-cost method; order state uses
 * optimistic locking (version column). Fills are transactional and
 * re-validate available cash/holdings at execution time.
 */
public class MatchingService implements MarketEngine.TickListener {

    private final OrderDao orderDao;
    private final TradeDao tradeDao;
    private final PositionDao positionDao;
    private final MiscDao miscDao;
    private final MarketEngine engine;
    private final com.tradesense.dao.UserDao userDao;
    private final PortfolioService portfolioService;

    public static final double COMMISSION_RATE = 0.0005; // 0.05%
    public static final double COMMISSION_MIN = 5.0;      // Rs 5 minimum
    public static final double SLIPPAGE_BPS = 8;          // 0.08% adverse

    public MatchingService(OrderDao orderDao, TradeDao tradeDao, PositionDao positionDao,
                           MiscDao miscDao, MarketEngine engine,
                           com.tradesense.dao.UserDao userDao,
                           PortfolioService portfolioService) {
        this.orderDao = orderDao;
        this.tradeDao = tradeDao;
        this.positionDao = positionDao;
        this.miscDao = miscDao;
        this.engine = engine;
        this.userDao = userDao;
        this.portfolioService = portfolioService;
        engine.addListener(this);
    }

    @Override
    public void onTick(List<Tick> ticks, double indexValue, String regimeLabel) {
        List<Order> open = orderDao.findOpenAll();
        for (Order o : open) {
            try {
                processOrder(o);
            } catch (Exception ignored) {
                // one bad order must not stall the engine
            }
        }
        checkAlerts(ticks);
    }

    /** Public hook for deterministic tick evaluation in tests and engine cycles. */
    public void processOrder(Order o) {
        double price = engine.lastPrice(o.getSymbol());
        if (price <= 0) return;

        switch (o.getType()) {
            case MARKET -> fillOrder(o, price, o.getRemainingQty());
            case LIMIT -> {
                if (o.getSide() == Order.Side.BUY && price <= o.getLimitPrice()) {
                    fillOrder(o, Math.min(price, o.getLimitPrice()), o.getRemainingQty());
                } else if (o.getSide() == Order.Side.SELL && price >= o.getLimitPrice()) {
                    fillOrder(o, Math.max(price, o.getLimitPrice()), o.getRemainingQty());
                }
            }
            case STOP -> {
                boolean triggered = (o.getSide() == Order.Side.BUY && price >= o.getStopPrice())
                        || (o.getSide() == Order.Side.SELL && price <= o.getStopPrice());
                if (triggered) fillOrder(o, price, o.getRemainingQty());
            }
            case STOP_LIMIT -> {
                boolean triggered = (o.getSide() == Order.Side.BUY && price >= o.getStopPrice())
                        || (o.getSide() == Order.Side.SELL && price <= o.getStopPrice());
                if (triggered && limitSatisfied(o, price)) {
                    fillOrder(o, price, o.getRemainingQty());
                }
            }
            case TRAILING_STOP -> handleTrailing(o, price);
        }
    }

    private boolean limitSatisfied(Order o, double price) {
        if (o.getVersion() < 0) return false;
        if (o.getLimitPrice() <= 0) return true;
        return (o.getSide() == Order.Side.BUY && price <= o.getLimitPrice())
                || (o.getSide() == Order.Side.SELL && price >= o.getLimitPrice());
    }

    private void handleTrailing(Order o, double price) {
        double ref = o.getTrailRefPrice();
        if (o.getSide() == Order.Side.SELL) {   // trailing stop on a long
            if (ref <= 0 || price > ref) {
                ref = price;
                orderDao.updateTrailRef(o.getId(), ref);
                o.setTrailRefPrice(ref);
            }
            if (price <= ref * (1 - o.getTrailPercent() / 100.0)) {
                fillOrder(o, price, o.getRemainingQty());
            }
        } else {                                // trailing stop on a buy-to-enter
            if (ref <= 0 || price < ref) {
                ref = price;
                orderDao.updateTrailRef(o.getId(), ref);
                o.setTrailRefPrice(ref);
            }
            if (price >= ref * (1 + o.getTrailPercent() / 100.0)) {
                fillOrder(o, price, o.getRemainingQty());
            }
        }
    }

    /** Compute execution price (including slippage for MARKET/STOP/TRAILING_STOP) and commission. */
    public static double executionPrice(Order.Type type, Order.Side side, double rawPrice) {
        double price = rawPrice;
        if (type == Order.Type.MARKET || type == Order.Type.STOP || type == Order.Type.TRAILING_STOP) {
            double slip = price * SLIPPAGE_BPS / 10000.0;
            price = side == Order.Side.BUY ? price + slip : price - slip;
        }
        return Math.round(price * 20.0) / 20.0;
    }

    public static double commissionFor(double grossValue) {
        double comm = Math.max(COMMISSION_MIN, grossValue * COMMISSION_RATE);
        return Math.round(comm * 100.0) / 100.0;
    }

    /** Execute a fill transactionally with optimistic locking and balance/holding guards. */
    @Transactional
    public boolean fillOrder(Order o, double rawPrice, int qty) {
        if (qty <= 0 || o.getRemainingQty() <= 0) return false;
        double price = executionPrice(o.getType(), o.getSide(), rawPrice);
        double gross = price * qty;
        double commission = commissionFor(gross);

        com.tradesense.dao.UserDao.UserRow u;
        try {
            u = userDao.findById(o.getUserId());
        } catch (Exception e) {
            throw new IllegalStateException("User lookup failed during fill", e);
        }
        if (u == null) return false;

        Position current = positionDao.findByUserAndSymbol(o.getUserId(), o.getSymbol());
        if (current == null) {
            current = new Position(o.getUserId(), o.getSymbol(), 0, 0, 0);
        }

        // Re-validate cash / holdings at execution time to prevent concurrent overdrafts
        if (o.getSide() == Order.Side.BUY) {
            double totalCost = gross + commission;
            if (u.cashBalance + 1e-6 < totalCost) {
                int rejected = orderDao.updateStateOptimistic(
                        o.getId(), o.getVersion(), Order.Status.REJECTED, o.getFilledQty());
                if (rejected > 0) {
                    miscDao.notify(o.getUserId(), String.format(
                            "Order #%d REJECTED: insufficient funds for %d %s @ %.2f",
                            o.getId(), qty, o.getSymbol(), price), "ORDER");
                    miscDao.audit(o.getUserId(), "ORDER_REJECTED", "Order #" + o.getId() + " insufficient funds");
                }
                return false;
            }
        } else {
            if (current.getQuantity() < qty) {
                int rejected = orderDao.updateStateOptimistic(
                        o.getId(), o.getVersion(), Order.Status.REJECTED, o.getFilledQty());
                if (rejected > 0) {
                    miscDao.notify(o.getUserId(), String.format(
                            "Order #%d REJECTED: insufficient holdings for %d %s (held %d)",
                            o.getId(), qty, o.getSymbol(), current.getQuantity()), "ORDER");
                    miscDao.audit(o.getUserId(), "ORDER_REJECTED", "Order #" + o.getId() + " insufficient holdings");
                }
                return false;
            }
        }

        int newFilled = o.getFilledQty() + qty;
        Order.Status next = newFilled >= o.getQuantity() ? Order.Status.FILLED
                : Order.Status.PARTIALLY_FILLED;
        int rows = orderDao.updateStateOptimistic(o.getId(), o.getVersion(), next, newFilled);
        if (rows == 0) return false; // optimistic-lock conflict: another thread filled/cancelled it

        Trade t = new Trade();
        t.setOrderId(o.getId());
        t.setUserId(o.getUserId());
        t.setSymbol(o.getSymbol());
        t.setSide(o.getSide());
        t.setQuantity(qty);
        t.setPrice(price);
        t.setCommission(commission);
        tradeDao.insert(t);

        applyPositionAndCash(o, u, current, price, qty, commission);

        miscDao.notify(o.getUserId(), String.format(
                "%s %d %s filled @ Rs %.2f (comm Rs %.2f)",
                o.getSide(), qty, o.getSymbol(), price, commission), "ORDER");
        miscDao.audit(o.getUserId(), "FILL", String.format(
                "%s %d %s @ %.2f order #%d", o.getSide(), qty, o.getSymbol(), price, o.getId()));
        return true;
    }

    /** Average-cost position update + cash movement. */
    private void applyPositionAndCash(Order o, com.tradesense.dao.UserDao.UserRow u,
                                      Position current, double price, int qty, double commission) {
        try {
            if (o.getSide() == Order.Side.BUY) {
                int newQty = current.getQuantity() + qty;
                double newAvg = (current.getAvgCost() * current.getQuantity() + price * qty) / newQty;
                positionDao.upsert(o.getUserId(), o.getSymbol(), newQty, newAvg,
                        current.getRealizedPnl());
                userDao.updateCashBalance(o.getUserId(),
                        Math.round((u.cashBalance - (price * qty) - commission) * 100.0) / 100.0);
            } else {
                int newQty = current.getQuantity() - qty;
                double realized = (price - current.getAvgCost()) * qty - commission;
                double newRealized = Math.round((current.getRealizedPnl() + realized) * 100.0) / 100.0;
                double carryCost = newQty == 0 ? 0 : current.getAvgCost();
                positionDao.upsert(o.getUserId(), o.getSymbol(), newQty, carryCost,
                        newRealized);
                userDao.updateCashBalance(o.getUserId(),
                        Math.round((u.cashBalance + (price * qty) - commission) * 100.0) / 100.0);
            }
        } catch (Exception e) {
            throw new IllegalStateException("Position/cash update failed", e);
        }
        try {
            portfolioService.recordEquitySnapshot(o.getUserId());
        } catch (Exception ignored) {
        }
    }

    // ---------------- price alerts ----------------

    public void checkAlerts(List<Tick> ticks) {
        try {
            List<Map<String, Object>> alerts = miscDao.activeAlerts();
            if (alerts.isEmpty()) return;
            for (Tick t : ticks) {
                for (Map<String, Object> a : alerts) {
                    String sym = str(a, "SYMBOL");
                    if (!t.getSymbol().equals(sym)) continue;
                    double threshold = num(a, "THRESHOLD");
                    long uid = (long) num(a, "USER_ID");
                    long id = (long) num(a, "ID");
                    String dir = str(a, "DIRECTION");
                    boolean hit = "ABOVE".equals(dir) ? t.getPrice() >= threshold
                            : t.getPrice() <= threshold;
                    if (hit) {
                        miscDao.markAlertTriggered(id);
                        miscDao.notify(uid, String.format(
                                "Alert: %s %s Rs %.2f - now Rs %.2f",
                                t.getSymbol(), dir, threshold, t.getPrice()), "ALERT");
                    }
                }
            }
        } catch (Exception ignored) {
        }
    }

    private static String str(Map<String, Object> m, String key) {
        for (Map.Entry<String, Object> e : m.entrySet()) {
            if (e.getKey().equalsIgnoreCase(key)) return String.valueOf(e.getValue());
        }
        return null;
    }

    private static double num(Map<String, Object> m, String key) {
        for (Map.Entry<String, Object> e : m.entrySet()) {
            if (e.getKey().equalsIgnoreCase(key)) {
                Object v = e.getValue();
                return v instanceof Number ? ((Number) v).doubleValue() : 0;
            }
        }
        return 0;
    }
}
