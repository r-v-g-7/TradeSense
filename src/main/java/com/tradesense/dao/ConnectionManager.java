package com.tradesense.dao;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.SQLException;

/**
 * Thin helper over the DataSource demonstrating classic connection
 * management with try-with-resources. Raw-JDBC DAOs use this; the
 * Spring DAOs use JdbcTemplate over the same pool.
 */
public class ConnectionManager {

    private final DataSource dataSource;

    public ConnectionManager(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    public Connection getConnection() throws SQLException {
        return dataSource.getConnection();
    }

    public DataSource getDataSource() {
        return dataSource;
    }
}
