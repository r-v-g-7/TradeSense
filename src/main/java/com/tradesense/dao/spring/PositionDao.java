package com.tradesense.dao.spring;

import com.tradesense.model.Position;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.util.List;

/** Spring JdbcTemplate DAO for aggregated positions (average-cost method). */
@Repository
public class PositionDao {

    private final JdbcTemplate jdbc;

    public PositionDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static final RowMapper<Position> MAPPER = (rs, i) -> new Position(
            rs.getLong("user_id"), rs.getString("symbol"), rs.getInt("quantity"),
            rs.getDouble("avg_cost"), rs.getDouble("realized_pnl"));

    public List<Position> findByUser(long userId) {
        return jdbc.query("SELECT * FROM positions WHERE user_id=? AND quantity <> 0 "
                + "ORDER BY symbol", MAPPER, userId);
    }

    /** Returns all positions for a user including closed ones (for total realized P&L). */
    public List<Position> findAllByUser(long userId) {
        return jdbc.query("SELECT * FROM positions WHERE user_id=? ORDER BY symbol", MAPPER, userId);
    }

    public Position findByUserAndSymbol(long userId, String symbol) {
        List<Position> l = jdbc.query("SELECT * FROM positions WHERE user_id=? AND symbol=?",
                MAPPER, userId, symbol);
        return l.isEmpty() ? null : l.get(0);
    }

    /** Insert-or-update a position row (H2 MERGE). */
    public void upsert(long userId, String symbol, int qty, double avgCost, double realizedPnl) {
        jdbc.update("MERGE INTO positions (user_id, symbol, quantity, avg_cost, realized_pnl) "
                + "KEY(user_id, symbol) VALUES (?,?,?,?,?)",
                userId, symbol, qty, avgCost, realizedPnl);
    }

    public List<Position> findAll() {
        return jdbc.query("SELECT * FROM positions WHERE quantity <> 0 ORDER BY user_id, symbol",
                MAPPER);
    }
}
