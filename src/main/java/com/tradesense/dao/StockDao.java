package com.tradesense.dao;

import com.tradesense.model.Stock;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/**
 * Raw-JDBC DAO for the stocks table. Plain PreparedStatement CRUD -
 * the classic JDBC layer of the syllabus, deliberately without Spring.
 */
public class StockDao {

    private final ConnectionManager cm;

    public StockDao(ConnectionManager cm) {
        this.cm = cm;
    }

    private static Stock mapRow(ResultSet rs) throws SQLException {
        Stock s = new Stock();
        s.setSymbol(rs.getString("symbol"));
        s.setName(rs.getString("name"));
        s.setSector(rs.getString("sector"));
        s.setReferencePrice(rs.getDouble("reference_price"));
        s.setVolatility(rs.getDouble("volatility"));
        s.setBeta(rs.getDouble("beta"));
        s.setSharesOutstanding(rs.getLong("shares_outstanding"));
        s.setPrevClose(rs.getDouble("prev_close"));
        s.setActive(rs.getBoolean("active"));
        return s;
    }

    public void insert(Stock s) throws SQLException {
        String sql = "INSERT INTO stocks (symbol, name, sector, reference_price, volatility, "
                + "beta, shares_outstanding, prev_close, active) VALUES (?,?,?,?,?,?,?,?,?)";
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, s.getSymbol());
            ps.setString(2, s.getName());
            ps.setString(3, s.getSector());
            ps.setDouble(4, s.getReferencePrice());
            ps.setDouble(5, s.getVolatility());
            ps.setDouble(6, s.getBeta());
            ps.setLong(7, s.getSharesOutstanding());
            ps.setDouble(8, s.getPrevClose() > 0 ? s.getPrevClose() : s.getReferencePrice());
            ps.setBoolean(9, s.isActive());
            ps.executeUpdate();
        }
    }

    public boolean exists(String symbol) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT 1 FROM stocks WHERE symbol = ?")) {
            ps.setString(1, symbol);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }

    public List<Stock> findAll() throws SQLException {
        List<Stock> out = new ArrayList<>();
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT * FROM stocks WHERE active = TRUE ORDER BY symbol");
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) out.add(mapRow(rs));
        }
        return out;
    }

    public List<String> findAllSymbols() throws SQLException {
        List<String> out = new ArrayList<>();
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT symbol FROM stocks WHERE active = TRUE ORDER BY symbol");
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) out.add(rs.getString(1));
        }
        return out;
    }

    public Stock findBySymbol(String symbol) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT * FROM stocks WHERE symbol = ?")) {
            ps.setString(1, symbol);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? mapRow(rs) : null;
            }
        }
    }

    public void delete(String symbol) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "DELETE FROM stocks WHERE symbol = ?")) {
            ps.setString(1, symbol);
            ps.executeUpdate();
        }
    }
}
