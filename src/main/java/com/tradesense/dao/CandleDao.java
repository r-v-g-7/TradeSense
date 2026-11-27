package com.tradesense.dao;

import com.tradesense.model.Candle;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/** Raw-JDBC DAO for daily candles (historical backfill for charts + indicators). */
public class CandleDao {

    private final ConnectionManager cm;

    public CandleDao(ConnectionManager cm) {
        this.cm = cm;
    }

    public void insertBatch(List<Candle> candles) throws SQLException {
        if (candles == null || candles.isEmpty()) return;
        String sql = "INSERT INTO candles (symbol, bar_interval, ts, open, high, low, close, volume) "
                + "VALUES (?,?,?,?,?,?,?,?)";
        try (Connection c = cm.getConnection()) {
            boolean oldAuto = c.getAutoCommit();
            c.setAutoCommit(false);
            try (PreparedStatement ps = c.prepareStatement(sql)) {
                for (Candle k : candles) {
                    ps.setString(1, k.getSymbol());
                    ps.setString(2, k.getInterval());
                    ps.setTimestamp(3, java.sql.Timestamp.valueOf(k.getTs()));
                    ps.setDouble(4, k.getOpen());
                    ps.setDouble(5, k.getHigh());
                    ps.setDouble(6, k.getLow());
                    ps.setDouble(7, k.getClose());
                    ps.setLong(8, k.getVolume());
                    ps.addBatch();
                }
                ps.executeBatch();
                c.commit();
            } catch (SQLException e) {
                c.rollback();
                throw e;
            } finally {
                c.setAutoCommit(oldAuto);
            }
        }
    }

    /** Latest N daily candles ascending for a symbol. */
    public List<Candle> findDaily(String symbol, int limit) throws SQLException {
        String sql = "SELECT * FROM candles WHERE symbol=? AND bar_interval='1d' "
                + "ORDER BY ts DESC LIMIT ?";
        List<Candle> out = new ArrayList<>();
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, symbol);
            ps.setInt(2, limit);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    out.add(new Candle(symbol, "1d",
                            rs.getTimestamp("ts").toLocalDateTime(),
                            rs.getDouble("open"), rs.getDouble("high"),
                            rs.getDouble("low"), rs.getDouble("close"),
                            rs.getLong("volume")));
                }
            }
        }
        // returned ascending (oldest first) for chart libraries
        java.util.Collections.reverse(out);
        return out;
    }

    public int countDaily(String symbol) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT COUNT(*) FROM candles WHERE symbol=? AND bar_interval='1d'")) {
            ps.setString(1, symbol);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? rs.getInt(1) : 0;
            }
        }
    }
}
