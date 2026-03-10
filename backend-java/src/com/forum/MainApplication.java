package com.forum;

import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpExchange;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;

public class MainApplication {
    private static final List<String> recentEvents = new ArrayList<>();
    private static final RevenueCalculator calculator = new RevenueCalculator();
    private static final EmailNotificationService emailService = new EmailNotificationService();

    public static void main(String[] args) throws IOException {
        int port = 8080;
        HttpServer server = HttpServer.create(new InetSocketAddress(port), 0);

        // YouTube Event Listener (API Key + Channel ID)
        String apiKey = System.getenv("YOUTUBE_API_KEY");
        if (apiKey == null || apiKey.isEmpty()) {
            apiKey = "AIzaSyBQxXEF0_Ax6GykPtLtzn87X9tD5wqf9wQ";
        }

        String channelId = System.getenv("YOUTUBE_CHANNEL_ID");
        // For @sriganthlegend — replace with your actual Channel ID (starts with UC) if
        // known
        if (channelId == null || channelId.isEmpty()) {
            System.out.println("[INFO] YOUTUBE_CHANNEL_ID not set. Listening for events...");
        }

        YouTubeEventListener listener = new YouTubeEventListener(apiKey, channelId);
        listener.startMonitoring(event -> {
            double delta = calculator.calculateIncrement(event);
            emailService.sendEventNotification(event, delta, calculator.getCurrentTotalRevenue());

            String eventLog = String.format(
                    "{\"type\":\"%s\", \"delta\":%d, \"rev\":%.2f, \"total\":%.2f, \"time\":%d}",
                    event.type, event.delta, delta, calculator.getCurrentTotalRevenue(), event.timestamp);

            synchronized (recentEvents) {
                recentEvents.add(0, eventLog);
                if (recentEvents.size() > 20)
                    recentEvents.remove(20);
            }

            System.out.println("NEW EVENT: " + event.type + " | Revenue +$" + delta);
        });

        // API Endpoint for the Dashboard
        server.createContext("/api/events", new HttpHandler() {
            @Override
            public void handle(HttpExchange exchange) throws IOException {
                exchange.getResponseHeaders().set("Content-Type", "application/json");
                exchange.getResponseHeaders().set("Access-Control-Allow-Origin", "*");

                String response;
                synchronized (recentEvents) {
                    response = "[" + String.join(",", recentEvents) + "]";
                }

                exchange.sendResponseHeaders(200, response.length());
                OutputStream os = exchange.getResponseBody();
                os.write(response.getBytes());
                os.close();
            }
        });

        server.start();
        System.out.println("Java Backend Service started on port " + port);
        System.out.println("Monitoring YouTube Activity...");
    }
}
