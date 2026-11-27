package com.tradesense.market;

import com.tradesense.model.Stock;

import java.util.Random;

/** Catalogue of news events the simulator can fire at a stock. */
public enum NewsType {
    EARNINGS_BEAT("%s smashes quarterly estimates; margins expand 340 bps"),
    EARNINGS_MISS("%s misses estimates; guidance cut spooks desks"),
    UPGRADE("Brokerage upgrades %s to BUY, raises target price"),
    DOWNGRADE("Brokerage downgrades %s to REDUCE citing rich valuations"),
    SCANDAL("%s hit by governance probe; stock under pressure"),
    CONTRACT_WIN("%s bags large multi-year order win");

    private final String template;

    NewsType(String template) {
        this.template = template;
    }

    public String headline(Stock s) {
        return String.format(template, s.getSymbol());
    }

    public static NewsType pick(Random rng) {
        NewsType[] v = values();
        return v[rng.nextInt(v.length)];
    }
}
