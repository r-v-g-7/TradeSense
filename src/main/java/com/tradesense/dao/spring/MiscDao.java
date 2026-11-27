package com.tradesense.dao.spring;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.util.List;

/** Watchlist, alerts, notifications, equity curve, audit log (JdbcTemplate). */
@Repository
public class MiscDao {

    private final JdbcTemplate jdbc;

    public MiscDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    // ------- watchlist -------

    public List<String> watchlist(long userId) {
        return jdbc.queryForList(
                "SELECT symbol FROM watchlist WHERE user_id=? ORDER BY symbol", String.class, userId);
    }

    public void addToWatchlist(long userId, String symbol) {
        jdbc.update("MERGE INTO watchlist (user_id, symbol) KEY(user_id, symbol) VALUES (?,?)",
                userId, symbol);
    }

    public void removeFromWatchlist(long userId, String symbol) {
        jdbc.update("DELETE FROM watchlist WHERE user_id=? AND symbol=?", userId, symbol);
    }

    // ------- price alerts -------

    public void createAlert(long userId, String symbol, String direction, double threshold) {
        jdbc.update("INSERT INTO price_alerts (user_id, symbol, direction, threshold) "
                + "VALUES (?,?,?,?)", userId, symbol, direction, threshold);
    }

    public int cancelAlert(long id, long userId) {
        return jdbc.update("UPDATE price_alerts SET status='CANCELLED' "
                + "WHERE id=? AND user_id=? AND status='ACTIVE'", id, userId);
    }

    public List<java.util.Map<String, Object>> activeAlerts() {
        return jdbc.queryForList("SELECT * FROM price_alerts WHERE status='ACTIVE'");
    }

    public void markAlertTriggered(long id) {
        jdbc.update("UPDATE price_alerts SET status='TRIGGERED', "
                + "triggered_at=CURRENT_TIMESTAMP WHERE id=?", id);
    }

    public List<java.util.Map<String, Object>> alertsByUser(long userId) {
        return jdbc.queryForList("SELECT * FROM price_alerts WHERE user_id=? "
                + "ORDER BY created_at DESC", userId);
    }

    // ------- notifications -------

    public void notify(long userId, String message, String kind) {
        jdbc.update("INSERT INTO notifications (user_id, message, kind) VALUES (?,?,?)",
                userId, message, kind);
    }

    public List<java.util.Map<String, Object>> notificationsByUser(long userId, int limit) {
        return jdbc.queryForList("SELECT * FROM notifications WHERE user_id=? "
                + "ORDER BY id DESC LIMIT ?", userId, limit);
    }

    public int unreadCount(long userId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM notifications WHERE user_id=? AND read=FALSE",
                Integer.class, userId);
        return n == null ? 0 : n;
    }

    public void markAllRead(long userId) {
        jdbc.update("UPDATE notifications SET read=TRUE WHERE user_id=?", userId);
    }

    // ------- equity curve -------

    public void recordEquity(long userId, double equity) {
        jdbc.update("MERGE INTO equity_curve KEY(user_id, ts) VALUES (?,?,?)", userId,
                new java.sql.Timestamp(System.currentTimeMillis()), equity);
    }

    public List<java.util.Map<String, Object>> equityHistory(long userId) {
        return jdbc.queryForList("SELECT ts, equity FROM equity_curve WHERE user_id=? "
                + "ORDER BY ts", userId);
    }

    // ------- audit log -------

    public void audit(Long userId, String action, String detail) {
        jdbc.update("INSERT INTO audit_log (user_id, action, detail) VALUES (?,?,?)",
                userId, action, detail == null ? "" : detail);
    }

    public List<java.util.Map<String, Object>> recentAudit(int limit) {
        return jdbc.queryForList("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", limit);
    }
}
