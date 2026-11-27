package com.tradesense.dao.spring;

import com.tradesense.model.Trade;
import com.tradesense.model.Order;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.util.List;

/** Spring JdbcTemplate DAO for executed trades. */
@Repository
public class TradeDao {

    private final JdbcTemplate jdbc;

    public TradeDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static final RowMapper<Trade> MAPPER = (rs, i) -> {
        Trade t = new Trade();
        t.setId(rs.getLong("id"));
        t.setOrderId(rs.getLong("order_id"));
        t.setUserId(rs.getLong("user_id"));
        t.setSymbol(rs.getString("symbol"));
        t.setSide(Order.Side.valueOf(rs.getString("side")));
        t.setQuantity(rs.getInt("quantity"));
        t.setPrice(rs.getDouble("price"));
        t.setCommission(rs.getDouble("commission"));
        Timestamp ts = rs.getTimestamp("executed_at");
        t.setExecutedAt(ts == null ? null : ts.toLocalDateTime());
        return t;
    };

    public void insert(Trade t) {
        String sql = "INSERT INTO trades (order_id, user_id, symbol, side, quantity, price, commission) "
                + "VALUES (?,?,?,?,?,?,?)";
        jdbc.update(sql, t.getOrderId(), t.getUserId(), t.getSymbol(), t.getSide().name(),
                t.getQuantity(), t.getPrice(), t.getCommission());
    }

    public List<Trade> findByUser(long userId, int limit) {
        return jdbc.query("SELECT * FROM trades WHERE user_id=? ORDER BY executed_at DESC, id DESC LIMIT ?",
                MAPPER, userId, limit);
    }

    public List<Trade> findRecent(int limit) {
        return jdbc.query("SELECT * FROM trades ORDER BY executed_at DESC, id DESC LIMIT ?", MAPPER, limit);
    }

    public int countByUser(long userId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM trades WHERE user_id=?", Integer.class, userId);
        return n == null ? 0 : n;
    }

    public int countAll() {
        Integer n = jdbc.queryForObject("SELECT COUNT(*) FROM trades", Integer.class);
        return n == null ? 0 : n;
    }

    public double totalTurnover() {
        Double v = jdbc.queryForObject("SELECT COALESCE(SUM(price * quantity), 0) FROM trades", Double.class);
        return v == null ? 0.0 : v;
    }
}
