package com.tradesense.dao.spring;

import com.tradesense.model.Order;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;
import org.springframework.stereotype.Repository;

import java.sql.PreparedStatement;
import java.sql.Statement;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;

/**
 * Spring JdbcTemplate DAO for orders - demonstrates the Spring JDBC
 * layer required by the project brief. Includes generated key retrieval
 * and optimistic-locking state UPDATE used by the matching engine.
 */
@Repository
public class OrderDao {

    private final JdbcTemplate jdbc;

    public OrderDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static final RowMapper<Order> MAPPER = (rs, i) -> {
        Order o = new Order();
        o.setId(rs.getLong("id"));
        o.setUserId(rs.getLong("user_id"));
        o.setSymbol(rs.getString("symbol"));
        o.setType(Order.Type.valueOf(rs.getString("type")));
        o.setSide(Order.Side.valueOf(rs.getString("side")));
        o.setQuantity(rs.getInt("quantity"));
        o.setFilledQty(rs.getInt("filled_qty"));
        o.setLimitPrice(rs.getDouble("limit_price"));
        o.setStopPrice(rs.getDouble("stop_price"));
        o.setTrailPercent(rs.getDouble("trail_percent"));
        o.setTrailRefPrice(rs.getDouble("trail_ref_price"));
        o.setTif(Order.Tif.valueOf(rs.getString("tif")));
        o.setStatus(Order.Status.valueOf(rs.getString("status")));
        o.setVersion(rs.getInt("version"));
        Timestamp p = rs.getTimestamp("placed_at");
        o.setPlacedAt(p == null ? null : p.toLocalDateTime());
        Timestamp u = rs.getTimestamp("updated_at");
        o.setUpdatedAt(u == null ? null : u.toLocalDateTime());
        return o;
    };

    public long insert(Order o) {
        String sql = "INSERT INTO orders (user_id, symbol, type, side, quantity, filled_qty, "
                + "limit_price, stop_price, trail_percent, trail_ref_price, tif, status, version) "
                + "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,0)";
        KeyHolder kh = new GeneratedKeyHolder();
        jdbc.update(con -> {
            PreparedStatement ps = con.prepareStatement(sql, new String[]{"id"});
            ps.setLong(1, o.getUserId());
            ps.setString(2, o.getSymbol());
            ps.setString(3, o.getType().name());
            ps.setString(4, o.getSide().name());
            ps.setInt(5, o.getQuantity());
            ps.setInt(6, o.getFilledQty());
            ps.setDouble(7, o.getLimitPrice());
            ps.setDouble(8, o.getStopPrice());
            ps.setDouble(9, o.getTrailPercent());
            ps.setDouble(10, o.getTrailRefPrice());
            ps.setString(11, o.getTif().name());
            ps.setString(12, o.getStatus().name());
            return ps;
        }, kh);
        long id = 0L;
        if (kh.getKeys() != null && !kh.getKeys().isEmpty()) {
            for (var e : kh.getKeys().entrySet()) {
                if (e.getKey().equalsIgnoreCase("ID") && e.getValue() instanceof Number) {
                    id = ((Number) e.getValue()).longValue();
                    break;
                }
            }
        }
        if (id == 0L && kh.getKey() != null) {
            id = kh.getKey().longValue();
        }
        o.setId(id);
        return id;
    }

    /**
     * Optimistic-locking update: bumps version and only applies if the
     * caller saw the current version. Returns rows affected (0 = conflict).
     */
    public int updateStateOptimistic(long id, int expectedVersion, Order.Status newStatus,
                                     int filledQty) {
        String sql = "UPDATE orders SET status=?, filled_qty=?, version=version+1, "
                + "updated_at=CURRENT_TIMESTAMP WHERE id=? AND version=? AND status IN ('OPEN','PARTIALLY_FILLED')";
        return jdbc.update(sql, newStatus.name(), filledQty, id, expectedVersion);
    }

    public int updateTrailRef(long id, double newRef) {
        return jdbc.update("UPDATE orders SET trail_ref_price=? WHERE id=?", newRef, id);
    }

    public Order findById(long id) {
        List<Order> l = jdbc.query("SELECT * FROM orders WHERE id=?", MAPPER, id);
        return l.isEmpty() ? null : l.get(0);
    }

    public List<Order> findOpenByUser(long userId) {
        return jdbc.query("SELECT * FROM orders WHERE user_id=? AND status IN "
                + "('OPEN','PARTIALLY_FILLED') ORDER BY placed_at DESC", MAPPER, userId);
    }

    public List<Order> findOpenAll() {
        return jdbc.query("SELECT * FROM orders WHERE status IN "
                + "('OPEN','PARTIALLY_FILLED') ORDER BY placed_at", MAPPER);
    }

    public List<Order> findByUser(long userId, int limit) {
        return jdbc.query("SELECT * FROM orders WHERE user_id=? ORDER BY placed_at DESC LIMIT ?",
                MAPPER, userId, limit);
    }

    public int cancel(long orderId, long userId) {
        return jdbc.update("UPDATE orders SET status='CANCELLED', version=version+1, "
                + "updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=? "
                + "AND status IN ('OPEN','PARTIALLY_FILLED')", orderId, userId);
    }

    public int expireDayOrders() {
        Timestamp cutoff = Timestamp.valueOf(LocalDateTime.now().minusHours(24));
        return jdbc.update("UPDATE orders SET status='EXPIRED', version=version+1, "
                + "updated_at=CURRENT_TIMESTAMP WHERE tif='DAY' AND status IN "
                + "('OPEN','PARTIALLY_FILLED') AND placed_at < ?", cutoff);
    }

    public List<Order> findRecent(int limit) {
        return jdbc.query("SELECT * FROM orders ORDER BY placed_at DESC LIMIT ?", MAPPER, limit);
    }

    public int countAll() {
        Integer n = jdbc.queryForObject("SELECT COUNT(*) FROM orders", Integer.class);
        return n == null ? 0 : n;
    }

    public int countOpen() {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM orders WHERE status IN ('OPEN','PARTIALLY_FILLED')", Integer.class);
        return n == null ? 0 : n;
    }
}
