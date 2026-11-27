package com.tradesense.integration;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import org.junit.jupiter.api.*;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.JdbcTemplate;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Timestamp;
import java.time.LocalDateTime;

import static org.junit.jupiter.api.Assertions.*;

public class DatabaseConstraintTest {

    private static HikariDataSource ds;
    private static JdbcTemplate jdbc;

    @BeforeAll
    static void init() throws Exception {
        HikariConfig cfg = new HikariConfig();
        cfg.setJdbcUrl("jdbc:h2:mem:tradesense_constraints;MODE=MySQL;DB_CLOSE_DELAY=-1");
        cfg.setUsername("sa");
        cfg.setPassword("");
        ds = new HikariDataSource(cfg);
        jdbc = new JdbcTemplate(ds);
        String schema = Files.readString(Path.of("src/main/resources/schema.sql"), StandardCharsets.UTF_8);
        for (String stmt : schema.split(";")) {
            String s = stmt.trim();
            if (!s.isEmpty()) jdbc.update(s);
        }
        jdbc.update("INSERT INTO users (id, username, password_hash, full_name, email, role) VALUES (1,'u1','h','User One','u1@ex.com','TRADER')");
        jdbc.update("INSERT INTO stocks (symbol, name, sector, reference_price, volatility, beta, shares_outstanding, prev_close) VALUES ('TCS','TCS','IT',3800,0.2,0.85,3600000000,3800)");
        jdbc.update("INSERT INTO orders (id, user_id, symbol, type, side, quantity) VALUES (1, 1, 'TCS', 'MARKET', 'BUY', 5)");
    }

    @AfterAll
    static void cleanup() { if (ds != null) ds.close(); }

    @Test
    @DisplayName("DB-01 Duplicate username rejected by UNIQUE constraint")
    void db01DuplicateUsername() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO users (username, password_hash, full_name, email) VALUES ('u1','h','Dup','dup@ex.com')"));
        System.out.println("ACTUAL DB-01: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-02 Duplicate email rejected by UNIQUE constraint")
    void db02DuplicateEmail() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO users (username, password_hash, full_name, email) VALUES ('u2','h','Dup','u1@ex.com')"));
        System.out.println("ACTUAL DB-02: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-03 Duplicate stock symbol rejected by PRIMARY KEY")
    void db03DuplicateStock() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO stocks (symbol, name, sector, reference_price, volatility, beta, shares_outstanding) VALUES ('TCS','Dup','IT',100,0.2,1,1000)"));
        System.out.println("ACTUAL DB-03: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-04 Order with non-existent user rejected by fk_order_user")
    void db04InvalidOrderUser() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO orders (user_id, symbol, type, side, quantity) VALUES (999,'TCS','MARKET','BUY',1)"));
        System.out.println("ACTUAL DB-04: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-05 Order with non-existent symbol rejected by fk_order_stock")
    void db05InvalidOrderStock() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO orders (user_id, symbol, type, side, quantity) VALUES (1,'NOSTOCK','MARKET','BUY',1)"));
        System.out.println("ACTUAL DB-05: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-06 Trade with non-existent order rejected by fk_trade_order")
    void db06InvalidTradeOrder() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO trades (order_id, user_id, symbol, side, quantity, price) VALUES (999,1,'TCS','BUY',1,3800)"));
        System.out.println("ACTUAL DB-06: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-07 Position with non-existent symbol rejected by fk_pos_stock")
    void db07InvalidPositionStock() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO positions (user_id, symbol, quantity, avg_cost) VALUES (1,'FAKE',10,100)"));
        System.out.println("ACTUAL DB-07: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-08 Price alert with non-existent user rejected by fk_alert_user")
    void db08InvalidAlertUser() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO price_alerts (user_id, symbol, direction, threshold) VALUES (999,'TCS','ABOVE',4000)"));
        System.out.println("ACTUAL DB-08: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-09 Duplicate candle primary key (symbol, bar_interval, ts) rejected")
    void db09DuplicateCandle() {
        Timestamp ts = Timestamp.valueOf(LocalDateTime.of(2026, 11, 20, 15, 30));
        jdbc.update("INSERT INTO candles VALUES ('TCS','1d',?,100,110,95,105,5000)", ts);
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("INSERT INTO candles VALUES ('TCS','1d',?,100,110,95,105,5000)", ts));
        System.out.println("ACTUAL DB-09: " + summarize(ex));
    }

    @Test
    @DisplayName("DB-10 Deleting a user who has orders is rejected by fk_order_user")
    void db10DeleteReferencedUser() {
        var ex = assertThrows(DataIntegrityViolationException.class, () ->
                jdbc.update("DELETE FROM users WHERE id = 1"));
        System.out.println("ACTUAL DB-10: " + summarize(ex));
    }

    private static String summarize(Throwable t) {
        Throwable root = t;
        while (root.getCause() != null) root = root.getCause();
        String msg = root.getMessage();
        return msg == null ? root.getClass().getSimpleName() : msg.split("\n")[0];
    }
}
