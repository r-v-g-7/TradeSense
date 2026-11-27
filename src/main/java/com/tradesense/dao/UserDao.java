package com.tradesense.dao;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * Raw-JDBC DAO for user accounts. Passwords are PBKDF2 hashes -
 * never stored or compared in plain text.
 */
public class UserDao {

    private final ConnectionManager cm;

    public UserDao(ConnectionManager cm) {
        this.cm = cm;
    }

    public static class UserRow {
        public long id;
        public String username;
        public String passwordHash;
        public String fullName;
        public String email;
        public String role;
        public double cashBalance;
        public LocalDateTime createdAt;
        public LocalDateTime lastLoginAt;
    }

    public void insert(UserRow u) throws SQLException {
        String sql = "INSERT INTO users (username, password_hash, full_name, email, role, cash_balance) "
                + "VALUES (?,?,?,?,?,?)";
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, u.username);
            ps.setString(2, u.passwordHash);
            ps.setString(3, u.fullName);
            ps.setString(4, u.email);
            ps.setString(5, u.role);
            ps.setDouble(6, u.cashBalance);
            ps.executeUpdate();
        }
    }

    public UserRow findByUsername(String username) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT * FROM users WHERE username = ?")) {
            ps.setString(1, username);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? mapRow(rs) : null;
            }
        }
    }

    public UserRow findById(long id) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT * FROM users WHERE id = ?")) {
            ps.setLong(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? mapRow(rs) : null;
            }
        }
    }

    public UserRow findByEmail(String email) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "SELECT * FROM users WHERE LOWER(email) = LOWER(?)")) {
            ps.setString(1, email);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? mapRow(rs) : null;
            }
        }
    }

    public int countAll() throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement("SELECT COUNT(*) FROM users");
             ResultSet rs = ps.executeQuery()) {
            return rs.next() ? rs.getInt(1) : 0;
        }
    }

    public void updateLastLogin(long id) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "UPDATE users SET last_login_at = CURRENT_TIMESTAMP WHERE id = ?")) {
            ps.setLong(1, id);
            ps.executeUpdate();
        }
    }

    public void updateCashBalance(long id, double balance) throws SQLException {
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement(
                     "UPDATE users SET cash_balance = ? WHERE id = ?")) {
            ps.setDouble(1, balance);
            ps.setLong(2, id);
            ps.executeUpdate();
        }
    }

    public List<UserRow> findAll() throws SQLException {
        List<UserRow> out = new ArrayList<>();
        try (Connection c = cm.getConnection();
             PreparedStatement ps = c.prepareStatement("SELECT * FROM users ORDER BY id");
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) out.add(mapRow(rs));
        }
        return out;
    }

    private static UserRow mapRow(ResultSet rs) throws SQLException {
        UserRow u = new UserRow();
        u.id = rs.getLong("id");
        u.username = rs.getString("username");
        u.passwordHash = rs.getString("password_hash");
        u.fullName = rs.getString("full_name");
        u.email = rs.getString("email");
        u.role = rs.getString("role");
        u.cashBalance = rs.getDouble("cash_balance");
        Timestamp ts = rs.getTimestamp("created_at");
        u.createdAt = ts == null ? null : ts.toLocalDateTime();
        Timestamp ll = rs.getTimestamp("last_login_at");
        u.lastLoginAt = ll == null ? null : ll.toLocalDateTime();
        return u;
    }
}
