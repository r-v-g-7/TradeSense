package com.tradesense.unit;

import com.tradesense.model.Candle;
import com.tradesense.model.Order;
import com.tradesense.ta.*;
import com.tradesense.trade.MatchingService;
import com.tradesense.web.controller.CandleJson;
import com.tradesense.web.controller.PasswordHasher;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

public class TradeSenseUnitTest {

    @Test
    @DisplayName("UT-01 SMA(3) warm-up and rolling arithmetic average")
    void ut01Sma() {
        Sma sma = new Sma(3);
        assertTrue(Double.isNaN(sma.push(10)));
        assertTrue(Double.isNaN(sma.push(20)));
        double v1 = sma.push(30);
        double v2 = sma.push(40);
        System.out.println("ACTUAL UT-01: sma[3]=" + v1 + ", sma[4]=" + v2);
        assertEquals(20.0, v1, 1e-9);
        assertEquals(30.0, v2, 1e-9);
    }

    @Test
    @DisplayName("UT-02 EMA(3) exponential smoothing with alpha=0.5")
    void ut02Ema() {
        Ema ema = new Ema(3); // alpha = 2/(3+1) = 0.5
        double e1 = ema.push(100);
        double e2 = ema.push(110);
        double e3 = ema.push(120);
        System.out.println("ACTUAL UT-02: e1=" + e1 + ", e2=" + e2 + ", e3=" + e3);
        assertEquals(100.0, e1, 1e-9);
        assertEquals(105.0, e2, 1e-9);
        assertEquals(112.5, e3, 1e-9);
    }

    @Test
    @DisplayName("UT-03 Wilder RSI(14) bounds on monotonic uptrend and downtrend")
    void ut03Rsi() {
        Rsi up = new Rsi(14);
        Rsi down = new Rsi(14);
        double upVal = Double.NaN, downVal = Double.NaN;
        for (int i = 0; i < 20; i++) {
            upVal = up.push(100 + i * 2.0);
            downVal = down.push(200 - i * 2.0);
        }
        System.out.println("ACTUAL UT-03: uptrend RSI=" + upVal + ", downtrend RSI=" + downVal);
        assertEquals(100.0, upVal, 1e-6);
        assertEquals(0.0, downVal, 1e-6);
    }

    @Test
    @DisplayName("UT-04 MACD(12,26,9) sign on sustained uptrend and downtrend")
    void ut04Macd() {
        Macd up = new Macd(12, 26, 9);
        Macd down = new Macd(12, 26, 9);
        double[] u = null, d = null;
        for (int i = 0; i < 45; i++) {
            u = up.push(100 + i * 3.0);
            d = down.push(500 - i * 3.0);
        }
        System.out.printf("ACTUAL UT-04: uptrend macd=%.2f hist=%.2f | downtrend macd=%.2f hist=%.2f%n",
                u[0], u[2], d[0], d[2]);
        assertTrue(u[0] > 0 && u[2] > 0);
        assertTrue(d[0] < 0 && d[2] < 0);
    }

    @Test
    @DisplayName("UT-05 Bollinger Bands(20,2) middle, upper and lower symmetry")
    void ut05Bollinger() {
        Bollinger bb = new Bollinger(20, 2.0);
        double[] res = null;
        for (int i = 0; i < 20; i++) {
            res = bb.push(i % 2 == 0 ? 100.0 : 110.0);
        }
        System.out.printf("ACTUAL UT-05: mid=%.2f, upper=%.2f, lower=%.2f%n", res[0], res[1], res[2]);
        assertEquals(105.0, res[0], 1e-6);
        assertEquals(115.0, res[1], 1e-6);
        assertEquals(95.0, res[2], 1e-6);
    }

    @Test
    @DisplayName("UT-06 Wilder ATR(14) and Stochastic %K/%D bounds")
    void ut06AtrAndStoch() {
        Atr atr = new Atr(14);
        Stochastic st = new Stochastic(14, 3);
        double atrVal = Double.NaN;
        double[] stVal = null;
        for (int i = 0; i < 25; i++) {
            double c = 100 + i;
            atrVal = atr.push(c + 4, c - 4, c);
            stVal = st.push(c + 4, c - 4, c);
        }
        System.out.printf("ACTUAL UT-06: ATR(14)=%.2f, Stoch %%K=%.2f %%D=%.2f%n", atrVal, stVal[0], stVal[1]);
        assertEquals(8.0, atrVal, 1e-6);
        assertTrue(stVal[0] >= 0 && stVal[0] <= 100);
        assertTrue(stVal[1] >= 0 && stVal[1] <= 100);
    }

    @Test
    @DisplayName("UT-07 OBV cumulative direction and VWAP typical price weighting")
    void ut07ObvAndVwap() {
        Obv obv = new Obv();
        obv.push(100, 1000);
        double o1 = obv.push(105, 2000); // +2000
        double o2 = obv.push(102, 500);  // +1500
        Vwap vwap = new Vwap();
        vwap.push(102, 98, 100, 1000);   // tp = 100
        double v2 = vwap.push(112, 108, 110, 3000); // tp = 110 -> (100*1000+110*3000)/4000 = 107.5
        System.out.printf("ACTUAL UT-07: OBV=%.0f -> %.0f | VWAP=%.2f%n", o1, o2, v2);
        assertEquals(2000.0, o1, 1e-6);
        assertEquals(1500.0, o2, 1e-6);
        assertEquals(107.5, v2, 1e-6);
    }

    @Test
    @DisplayName("UT-08 TechnicalAnalysisService composite signal over 80 bars")
    void ut08CompositeSignal() {
        TechnicalAnalysisService svc = new TechnicalAnalysisService();
        List<Candle> bull = new ArrayList<>();
        List<Candle> bear = new ArrayList<>();
        LocalDateTime t0 = LocalDateTime.of(2026, 1, 1, 15, 30);
        for (int i = 0; i < 80; i++) {
            double bp = 1000 + i * 8.0;
            bull.add(new Candle("TCS", "1d", t0.plusDays(i), bp - 3, bp + 5, bp - 5, bp, 100_000 + i * 1000L));
            double sp = 2000 - i * 8.0;
            bear.add(new Candle("TCS", "1d", t0.plusDays(i), sp + 3, sp + 5, sp - 5, sp, 100_000 + i * 1000L));
        }
        var rBull = svc.analyze("TCS", bull);
        var rBear = svc.analyze("TCS", bear);
        System.out.printf("ACTUAL UT-08: bull=%s (score=%.1f, readings=%d) | bear=%s (score=%.1f)%n",
                rBull.compositeSignal, rBull.score, rBull.readings.size(), rBear.compositeSignal, rBear.score);
        assertEquals(9, rBull.readings.size());
        assertTrue(rBull.score > 0);
        assertTrue(rBear.score < 0);
    }

    @Test
    @DisplayName("UT-09 Salted PBKDF2-HMAC-SHA256 password hashing (210k iterations)")
    void ut09PasswordHashing() {
        String h1 = PasswordHasher.hash("TradeSense@2026");
        String h2 = PasswordHasher.hash("TradeSense@2026");
        boolean ok1 = PasswordHasher.verify("TradeSense@2026", h1);
        boolean ok2 = PasswordHasher.verify("TradeSense@2026", h2);
        boolean wrongCase = PasswordHasher.verify("tradesense@2026", h1);
        System.out.println("ACTUAL UT-09: prefix=" + h1.substring(0, 14) + "..., hashesDiffer=" + !h1.equals(h2)
                + ", verify=" + (ok1 && ok2) + ", wrongCase=" + wrongCase);
        assertTrue(h1.startsWith("pbkdf2:210000:"));
        assertNotEquals(h1, h2);
        assertTrue(ok1 && ok2);
        assertFalse(wrongCase);
    }

    @Test
    @DisplayName("UT-10 Execution slippage, brokerage minimum, and ISO CandleJson output")
    void ut10ExecutionAndCandleJson() {
        double buyPx = MatchingService.executionPrice(Order.Type.MARKET, Order.Side.BUY, 1000.0);
        double sellPx = MatchingService.executionPrice(Order.Type.MARKET, Order.Side.SELL, 1000.0);
        double minComm = MatchingService.commissionFor(5000.0);   // 2.50 -> min 5.00
        double pctComm = MatchingService.commissionFor(100_000.0); // 50.00
        String json = CandleJson.dailyJson(List.of(
                new Candle("TCS", "1d", LocalDateTime.of(2026, 11, 25, 15, 30), 3800, 3850, 3790, 3840, 50000),
                new Candle("TCS", "1d", LocalDateTime.of(2026, 11, 25, 15, 30), 3800, 3855, 3790, 3845, 52000)
        ));
        System.out.printf("ACTUAL UT-10: buyPx=%.2f, sellPx=%.2f, comm(5k)=%.2f, comm(100k)=%.2f, json=%s%n",
                buyPx, sellPx, minComm, pctComm, json);
        assertEquals(1000.80, buyPx, 1e-6);
        assertEquals(999.20, sellPx, 1e-6);
        assertEquals(5.0, minComm, 1e-6);
        assertEquals(50.0, pctComm, 1e-6);
        assertTrue(json.contains("\"time\":\"2026-11-25\"") && json.contains("\"close\":3845.0"));
    }
}
