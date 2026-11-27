package com.tradesense.web;

import com.tradesense.market.MarketEngine;
import com.tradesense.model.Tick;
import jakarta.servlet.AsyncContext;
import jakarta.servlet.AsyncEvent;
import jakarta.servlet.AsyncListener;
import jakarta.servlet.ServletConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Server-Sent Events stream of live market data.
 *
 * Demonstrates Jakarta Servlet async processing outside Spring MVC: each client
 * registers a TickListener with the MarketEngine; every engine tick is pushed
 * as an "event: tick" SSE frame containing index value, regime, feed source,
 * and full quote deltas. Dead clients are automatically pruned on error/close.
 */
public class MarketStreamServlet extends HttpServlet {

    private class Client implements MarketEngine.TickListener {
        final AsyncContext async;
        final MarketEngine engineRef;
        volatile boolean closed = false;

        Client(AsyncContext async, MarketEngine engine) {
            this.async = async;
            this.engineRef = engine;
        }

        @Override
        public void onTick(List<Tick> ticks, double indexValue, String regimeLabel) {
            if (closed) return;
            try {
                StringBuilder sb = new StringBuilder(2048);
                sb.append("event: tick\n");
                sb.append("data: {\"index\":").append(round2(indexValue))
                  .append(",\"regime\":\"").append(escape(regimeLabel)).append("\"")
                  .append(",\"feed\":\"").append(escape(engineRef.feedLabel())).append("\"")
                  .append(",\"quotes\":[");
                boolean first = true;
                for (Tick t : ticks) {
                    Map<String, Object> q = engineRef.quoteOf(t.getSymbol());
                    if (q == null) continue;
                    if (!first) sb.append(',');
                    first = false;
                    sb.append("{\"s\":\"").append(q.get("symbol"))
                      .append("\",\"p\":").append(q.get("last"))
                      .append(",\"chg\":").append(q.get("change"))
                      .append(",\"chgp\":").append(q.get("changePercent"))
                      .append(",\"h\":").append(q.get("high"))
                      .append(",\"l\":").append(q.get("low"))
                      .append(",\"v\":").append(q.get("volume"))
                      .append('}');
                }
                sb.append("]}\n\n");
                synchronized (async) {
                    if (closed) return;
                    ServletOutputStream out = async.getResponse().getOutputStream();
                    out.write(sb.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                    out.flush();
                }
            } catch (Exception e) {
                removeClient(this);
            }
        }
    }

    private final List<Client> clients = new CopyOnWriteArrayList<>();
    private MarketEngine engine;

    @Override
    public void init(ServletConfig config) throws ServletException {
        super.init(config);
        var ctx = org.springframework.web.context.support.WebApplicationContextUtils
                .getRequiredWebApplicationContext(config.getServletContext());
        this.engine = ctx.getBean(MarketEngine.class);
    }

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws IOException {
        resp.setContentType("text/event-stream");
        resp.setCharacterEncoding("UTF-8");
        resp.setHeader("Cache-Control", "no-cache");
        resp.setHeader("Connection", "keep-alive");
        resp.setHeader("X-Accel-Buffering", "no");

        AsyncContext async = req.startAsync();
        async.setTimeout(0);
        Client client = new Client(async, engine);
        async.addListener(new AsyncListener() {
            @Override public void onComplete(AsyncEvent event) { removeClient(client); }
            @Override public void onTimeout(AsyncEvent event) { removeClient(client); }
            @Override public void onError(AsyncEvent event) { removeClient(client); }
            @Override public void onStartAsync(AsyncEvent event) {}
        });
        engine.addListener(client);
        clients.add(client);

        // Initial snapshot so the browser paints immediately
        StringBuilder sb = new StringBuilder(3072);
        sb.append("event: snapshot\n");
        sb.append("data: {\"index\":").append(round2(engine.indexValue()))
          .append(",\"regime\":\"").append(escape(engine.getRegime().name())).append("\"")
          .append(",\"feed\":\"").append(escape(engine.feedLabel())).append("\"")
          .append(",\"quotes\":[");
        boolean first = true;
        for (Map<String, Object> q : engine.snapshot()) {
            if (!first) sb.append(',');
            first = false;
            sb.append("{\"s\":\"").append(q.get("symbol"))
              .append("\",\"p\":").append(q.get("last"))
              .append(",\"chg\":").append(q.get("change"))
              .append(",\"chgp\":").append(q.get("changePercent"))
              .append(",\"h\":").append(q.get("high"))
              .append(",\"l\":").append(q.get("low"))
              .append(",\"v\":").append(q.get("volume"))
              .append('}');
        }
        sb.append("]}\n\n");
        try {
            synchronized (async) {
                ServletOutputStream out = resp.getOutputStream();
                out.write(sb.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                out.flush();
            }
        } catch (IOException e) {
            removeClient(client);
        }
    }

    private void removeClient(Client client) {
        if (client.closed) return;
        client.closed = true;
        engine.removeListener(client);
        clients.remove(client);
        try {
            client.async.complete();
        } catch (Exception ignored) {
        }
    }

    @Override
    public void destroy() {
        for (Client c : clients) {
            removeClient(c);
        }
        clients.clear();
        super.destroy();
    }

    private static String round2(double x) {
        return String.valueOf(Math.round(x * 100.0) / 100.0);
    }

    private static String escape(String s) {
        return s == null ? "" : s.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}
