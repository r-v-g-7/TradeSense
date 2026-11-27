package com.tradesense.trade;

import com.tradesense.dao.UserDao;
import com.tradesense.dao.spring.MiscDao;
import com.tradesense.dao.spring.PositionDao;
import com.tradesense.dao.spring.TradeDao;
import com.tradesense.market.MarketEngine;
import com.tradesense.model.Position;
import com.tradesense.model.Trade;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Portfolio analytics: positions marked to market, realized/unrealized P&L,
 * equity curve, Sharpe ratio, max drawdown, win rate, and sector allocation.
 */
@Service
public class PortfolioService {

    private final PositionDao positionDao;
    private final TradeDao tradeDao;
    private final MiscDao miscDao;
    private final MarketEngine engine;
    private final UserDao userDao;

    public PortfolioService(PositionDao positionDao, TradeDao tradeDao, MiscDao miscDao,
                            MarketEngine engine, UserDao userDao) {
        this.positionDao = positionDao;
        this.tradeDao = tradeDao;
        this.miscDao = miscDao;
        this.engine = engine;
        this.userDao = userDao;
    }

    /** Marked-to-market view of one holding. Getters required for JSP EL. */
    public static class HoldingView {
        public String symbol;
        public int qty;
        public double avgCost;
        public double last;
        public double marketValue;
        public double unrealizedPnl;
        public double unrealizedPct;
        public double realizedPnl;
        public double weightPct;

        public String getSymbol() { return symbol; }
        public int getQty() { return qty; }
        public double getAvgCost() { return avgCost; }
        public double getLast() { return last; }
        public double getMarketValue() { return marketValue; }
        public double getUnrealizedPnl() { return unrealizedPnl; }
        public double getUnrealizedPct() { return unrealizedPct; }
        public double getRealizedPnl() { return realizedPnl; }
        public double getWeightPct() { return weightPct; }
    }

    /** Full portfolio snapshot for a user. */
    public Map<String, Object> portfolio(long userId) {
        UserDao.UserRow u;
        try {
            u = userDao.findById(userId);
        } catch (Exception e) {
            return Collections.singletonMap("error", "user lookup failed");
        }
        if (u == null) {
            return Collections.singletonMap("error", "user not found");
        }
        double cash = u.cashBalance;

        List<HoldingView> holdings = new ArrayList<>();
        double mv = 0, unrealized = 0, realized = 0;
        List<Position> allPositions;
        try {
            allPositions = positionDao.findAllByUser(userId);
        } catch (Exception e) {
            allPositions = new ArrayList<>();
        }
        for (Position p : allPositions) {
            realized += p.getRealizedPnl();
            if (p.getQuantity() == 0) continue; // closed position contributes to realized P&L only
            HoldingView h = new HoldingView();
            h.symbol = p.getSymbol();
            h.qty = p.getQuantity();
            h.avgCost = round2(p.getAvgCost());
            h.last = round2(engine.lastPrice(p.getSymbol()));
            h.marketValue = round2(h.qty * h.last);
            h.unrealizedPnl = round2(h.qty * (h.last - p.getAvgCost()));
            h.unrealizedPct = p.getAvgCost() > 0 ? round2(h.unrealizedPnl / (h.qty * p.getAvgCost()) * 100.0) : 0;
            h.realizedPnl = round2(p.getRealizedPnl());
            mv += h.marketValue;
            unrealized += h.unrealizedPnl;
            holdings.add(h);
        }
        for (HoldingView h : holdings) {
            h.weightPct = mv > 0 ? round2(h.marketValue / mv * 100.0) : 0;
        }

        double equity = cash + mv;
        double startingCapital = 1_000_000;

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("cash", round2(cash));
        out.put("holdings", holdings);
        out.put("marketValue", round2(mv));
        out.put("unrealizedPnl", round2(unrealized));
        out.put("realizedPnl", round2(realized));
        out.put("totalPnl", round2(unrealized + realized));
        out.put("equity", round2(equity));
        out.put("returnPct", round2((equity - startingCapital) / startingCapital * 100.0));
        out.put("startingCapital", startingCapital);

        List<Map<String, Object>> eq = null;
        try {
            eq = miscDao.equityHistory(userId);
        } catch (Exception ignored) {
        }
        if (eq != null && eq.size() >= 2) {
            double[] values = new double[eq.size()];
            for (int i = 0; i < eq.size(); i++) {
                values[i] = numCaseInsensitive(eq.get(i), "EQUITY");
            }
            double first = values[0];
            double lastv = values[values.length - 1];
            double sharpe = 0;
            double mdd = 0;
            if (first > 0) {
                long pts = values.length;
                double totalReturn = lastv / first - 1.0;
                double[] rets = new double[values.length - 1];
                double mean = 0;
                for (int i = 1; i < values.length; i++) {
                    rets[i - 1] = values[i - 1] > 0 ? (values[i] / values[i - 1] - 1.0) : 0.0;
                    mean += rets[i - 1];
                }
                mean /= rets.length;
                double var = 0;
                for (double x : rets) var += (x - mean) * (x - mean);
                var /= rets.length;
                double sd = Math.sqrt(var);
                sharpe = sd > 1e-12 ? mean / sd : 0;
                double peak = values[0];
                for (double v : values) {
                    if (v > peak) peak = v;
                    if (peak > 0) {
                        double dd = (peak - v) / peak;
                        if (dd > mdd) mdd = dd;
                    }
                }
                out.put("periodReturn", round2(totalReturn * 100.0));
                out.put("points", pts);
            }
            out.put("metricsAvailable", true);
            out.put("sharpe", round2(sharpe));
            out.put("maxDrawdown", round2(mdd * 100.0));
        } else {
            out.put("metricsAvailable", false);
            out.put("sharpe", 0.0);
            out.put("maxDrawdown", 0.0);
            out.put("points", eq == null ? 0 : eq.size());
        }
        out.put("winRate", round2(winRate(userId)));
        out.put("tradeCount", tradeDao.countByUser(userId));
        out.put("equityCurve", eq);
        out.put("equityCurveJson", equityCurveJson(eq));
        out.put("sectorAllocation", sectorAllocation(holdings, mv));
        return out;
    }

    /**
     * Equity curve as Lightweight-Charts JSON: [{time: <epoch sec>, value}].
     * Strictly ascending and deduplicated by epoch second.
     */
    private String equityCurveJson(List<Map<String, Object>> eq) {
        if (eq == null || eq.isEmpty()) return "[]";
        Map<Long, Double> bySec = new TreeMap<>();
        for (Map<String, Object> row : eq) {
            java.sql.Timestamp ts = null;
            double val = 0;
            for (Map.Entry<String, Object> e : row.entrySet()) {
                String k = e.getKey().toUpperCase();
                if (k.equals("TS") && e.getValue() instanceof java.sql.Timestamp) {
                    ts = (java.sql.Timestamp) e.getValue();
                } else if (k.equals("EQUITY") && e.getValue() instanceof Number) {
                    val = ((Number) e.getValue()).doubleValue();
                }
            }
            if (ts == null) continue;
            bySec.put(ts.getTime() / 1000L, round2(val));
        }
        if (bySec.isEmpty()) return "[]";
        StringBuilder sb = new StringBuilder(40 * bySec.size() + 2);
        sb.append('[');
        boolean first = true;
        for (Map.Entry<Long, Double> e : bySec.entrySet()) {
            if (!first) sb.append(',');
            first = false;
            sb.append("{\"time\":").append(e.getKey())
              .append(",\"value\":").append(e.getValue())
              .append('}');
        }
        sb.append(']');
        return sb.toString();
    }

    /** Win rate over round-trip sells vs average-cost basis. */
    private double winRate(long userId) {
        List<Trade> trades = tradeDao.findByUser(userId, 1000);
        List<Trade> asc = new ArrayList<>(trades);
        Collections.reverse(asc);
        Map<String, Double> costPerShare = new LinkedHashMap<>();
        Map<String, Integer> openShares = new LinkedHashMap<>();
        int wins = 0, total = 0;
        for (Trade t : asc) {
            String sym = t.getSymbol();
            if (t.getSide() == com.tradesense.model.Order.Side.BUY) {
                int prevQty = openShares.getOrDefault(sym, 0);
                double prevCost = costPerShare.getOrDefault(sym, 0.0);
                double newCost = (prevCost * prevQty + t.getPrice() * t.getQuantity())
                        / (prevQty + t.getQuantity());
                openShares.put(sym, prevQty + t.getQuantity());
                costPerShare.put(sym, newCost);
            } else {
                Double basis = costPerShare.get(sym);
                if (basis == null) continue;
                total++;
                if (t.getPrice() > basis) wins++;
                int newQty = Math.max(0, openShares.getOrDefault(sym, 0) - t.getQuantity());
                openShares.put(sym, newQty);
                if (newQty == 0) costPerShare.remove(sym);
            }
        }
        return total == 0 ? 0 : (double) wins / total * 100.0;
    }

    private List<Map<String, Object>> sectorAllocation(List<HoldingView> holdings, double totalMv) {
        List<Map<String, Object>> out = new ArrayList<>();
        Map<String, Double> bySector = new LinkedHashMap<>();
        for (HoldingView h : holdings) {
            String sector = "Other";
            for (com.tradesense.model.Stock s : engine.listStocks()) {
                if (s.getSymbol().equals(h.symbol)) {
                    sector = s.getSector();
                    break;
                }
            }
            bySector.merge(sector, h.marketValue, Double::sum);
        }
        for (Map.Entry<String, Double> e : bySector.entrySet()) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("sector", e.getKey());
            m.put("value", round2(e.getValue()));
            m.put("pctOfMv", totalMv > 0 ? round2(e.getValue() / totalMv * 100.0) : 0.0);
            out.add(m);
        }
        out.sort((a, b) -> Double.compare((Double) b.get("value"), (Double) a.get("value")));
        return out;
    }

    /** Snapshot equity into the curve (called on fills + periodically). */
    public void recordEquitySnapshot(long userId) {
        try {
            UserDao.UserRow u = userDao.findById(userId);
            if (u == null) return;
            double mv = 0;
            for (Position p : positionDao.findByUser(userId)) {
                mv += p.getQuantity() * engine.lastPrice(p.getSymbol());
            }
            miscDao.recordEquity(userId, round2(u.cashBalance + mv));
        } catch (Exception ignored) {
        }
    }

    private static double numCaseInsensitive(Map<String, Object> m, String key) {
        if (m == null) return 0;
        for (Map.Entry<String, Object> e : m.entrySet()) {
            if (e.getKey().equalsIgnoreCase(key) && e.getValue() instanceof Number) {
                return ((Number) e.getValue()).doubleValue();
            }
        }
        return 0;
    }

    private static double round2(double x) {
        return Math.round(x * 100.0) / 100.0;
    }
}
