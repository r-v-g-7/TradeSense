-- ============================================================
-- TradeSense schema  (H2, MySQL-compatible dialect)
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(40)  NOT NULL UNIQUE,
    password_hash   VARCHAR(160) NOT NULL,
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    role            VARCHAR(10)  NOT NULL DEFAULT 'TRADER',   -- TRADER | ADMIN
    cash_balance    DECIMAL(16,2) NOT NULL DEFAULT 1000000,   -- starting paper capital
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at   TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stocks (
    symbol            VARCHAR(12) PRIMARY KEY,
    name              VARCHAR(100) NOT NULL,
    sector            VARCHAR(60)  NOT NULL,
    reference_price   DECIMAL(12,2) NOT NULL,
    volatility        DECIMAL(6,4)  NOT NULL,
    beta              DECIMAL(5,3)  NOT NULL,
    shares_outstanding BIGINT       NOT NULL,
    prev_close        DECIMAL(12,2) NOT NULL DEFAULT 100,
    active            BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS candles (
    symbol       VARCHAR(12) NOT NULL,
    bar_interval VARCHAR(4)  NOT NULL,         -- '1d' (interval is reserved in H2 2.x)
    ts           TIMESTAMP   NOT NULL,
    open         DECIMAL(12,2) NOT NULL,
    high         DECIMAL(12,2) NOT NULL,
    low          DECIMAL(12,2) NOT NULL,
    close        DECIMAL(12,2) NOT NULL,
    volume       BIGINT NOT NULL,
    PRIMARY KEY (symbol, bar_interval, ts)
);

CREATE TABLE IF NOT EXISTS orders (
    id             BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id        BIGINT  NOT NULL,
    symbol         VARCHAR(12) NOT NULL,
    type           VARCHAR(14) NOT NULL,      -- MARKET|LIMIT|STOP|STOP_LIMIT|TRAILING_STOP
    side           VARCHAR(4)  NOT NULL,      -- BUY|SELL
    quantity       INT     NOT NULL,
    filled_qty     INT     NOT NULL DEFAULT 0,
    limit_price    DECIMAL(12,2) DEFAULT 0,
    stop_price     DECIMAL(12,2) DEFAULT 0,
    trail_percent  DECIMAL(5,2)  DEFAULT 0,
    trail_ref_price DECIMAL(12,2) DEFAULT 0,
    tif            VARCHAR(3)   NOT NULL DEFAULT 'DAY',
    status         VARCHAR(16)  NOT NULL DEFAULT 'OPEN',
    version        INT NOT NULL DEFAULT 0,
    placed_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_order_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_order_stock FOREIGN KEY (symbol) REFERENCES stocks(symbol)
);

CREATE TABLE IF NOT EXISTS trades (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id    BIGINT NOT NULL,
    user_id     BIGINT NOT NULL,
    symbol      VARCHAR(12) NOT NULL,
    side        VARCHAR(4)  NOT NULL,
    quantity    INT    NOT NULL,
    price       DECIMAL(12,2) NOT NULL,
    commission  DECIMAL(10,2) NOT NULL DEFAULT 0,
    executed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_trade_order FOREIGN KEY (order_id) REFERENCES orders(id),
    CONSTRAINT fk_trade_user  FOREIGN KEY (user_id)  REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS positions (
    user_id      BIGINT NOT NULL,
    symbol       VARCHAR(12) NOT NULL,
    quantity     INT  NOT NULL DEFAULT 0,
    avg_cost     DECIMAL(12,4) NOT NULL DEFAULT 0,
    realized_pnl DECIMAL(16,2) NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, symbol),
    CONSTRAINT fk_pos_user  FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_pos_stock FOREIGN KEY (symbol) REFERENCES stocks(symbol)
);

CREATE TABLE IF NOT EXISTS watchlist (
    user_id    BIGINT NOT NULL,
    symbol     VARCHAR(12) NOT NULL,
    added_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, symbol)
);

CREATE TABLE IF NOT EXISTS price_alerts (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id     BIGINT NOT NULL,
    symbol      VARCHAR(12) NOT NULL,
    direction   VARCHAR(5) NOT NULL,     -- ABOVE / BELOW
    threshold   DECIMAL(12,2) NOT NULL,
    status      VARCHAR(10) NOT NULL DEFAULT 'ACTIVE',   -- ACTIVE | TRIGGERED | CANCELLED
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    triggered_at TIMESTAMP,
    CONSTRAINT fk_alert_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id    BIGINT NOT NULL,
    message    VARCHAR(400) NOT NULL,
    kind       VARCHAR(12) NOT NULL DEFAULT 'INFO',  -- INFO | ORDER | ALERT | ADMIN
       read      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS equity_curve (
    user_id    BIGINT NOT NULL,
    ts         TIMESTAMP NOT NULL,
    equity    DECIMAL(16,2) NOT NULL,
    PRIMARY KEY (user_id, ts)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id    BIGINT,
    action     VARCHAR(60) NOT NULL,
    detail     VARCHAR(500),
    at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_candles_symbol ON candles(symbol, bar_interval, ts);
CREATE INDEX IF NOT EXISTS idx_orders_user   ON orders(user_id, status);
CREATE INDEX IF NOT EXISTS idx_trades_user   ON trades(user_id, executed_at);
CREATE INDEX IF NOT EXISTS idx_notif_user    ON notifications(user_id, read);
CREATE INDEX IF NOT EXISTS idx_alerts_user  ON price_alerts(user_id, status);
