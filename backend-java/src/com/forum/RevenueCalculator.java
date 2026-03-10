package com.forum;

public class RevenueCalculator {
    private double currentTotalRevenue = 0.0;

    // Configurable multipliers
    private double viewMultiplier = 0.50; // Each view adds $0.50
    private double likeMultiplier = 5.00; // Each like adds $5.00
    private double subscriberMultiplier = 50.0; // Each subscriber adds $50.00

    public double calculateIncrement(YouTubeEventListener.YouTubeEvent event) {
        double increment = 0;
        switch (event.type) {
            case "VIEW":
                increment = event.delta * viewMultiplier;
                break;
            case "LIKE":
                increment = event.delta * likeMultiplier;
                break;
            case "SUBSCRIBER":
                increment = event.delta * subscriberMultiplier;
                break;
            case "VIDEO":
                increment = event.delta * 200.0; // Significant bonus for new video upload
                break;
        }
        currentTotalRevenue += increment;
        return increment;
    }

    public double getCurrentTotalRevenue() {
        return currentTotalRevenue;
    }

    public void setCurrentTotalRevenue(double revenue) {
        this.currentTotalRevenue = revenue;
    }
}
