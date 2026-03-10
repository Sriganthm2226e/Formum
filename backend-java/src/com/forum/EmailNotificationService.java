package com.forum;

import java.util.Date;

public class EmailNotificationService {
    // To enable production emails, set SMTP_EMAIL and SMTP_PASSWORD environment
    // variables
    // and include javax.mail JAR in the classpath.
    private final String[] recipients = {
            "sriganthlegend@gmail.com",
            "sriganthm2006@gmail.com"
    };

    public void sendEventNotification(YouTubeEventListener.YouTubeEvent event, double revenueDelta,
            double totalRevenue) {
        String subject = "\uD83D\uDE80 YouTube Activity Alert: " + event.type;
        String content = String.format(
                "YouTube Event Detected!\n\n" +
                        "Event Type: %s\n" +
                        "Metric Change: +%d\n" +
                        "New Metric Value: %d\n" +
                        "Revenue Increase: $%.2f\n" +
                        "Current Total Revenue: $%.2f\n" +
                        "Timestamp: %s\n\n" +
                        "This is an automated notification from Forum Revenue Engine.",
                event.type, event.delta, event.newValue, revenueDelta, totalRevenue,
                new Date(event.timestamp).toString());

        System.out.println("------------------------------------------");
        System.out.println("SENDING EMAIL NOTIFICATION...");
        System.out.println("Subject: " + subject);
        for (String recipient : recipients) {
            System.out.println("To: " + recipient);
            trySendEmail(recipient, subject, content);
        }
        System.out.println("------------------------------------------");
    }

    private void trySendEmail(String to, String subject, String body) {
        String senderEmail = System.getenv("SMTP_EMAIL");
        String senderPass = System.getenv("SMTP_PASSWORD");

        if (senderEmail == null || senderPass == null) {
            System.out.println("[SMTP MOCK] Credentials missing. Set SMTP_EMAIL and SMTP_PASSWORD.");
            System.out.println("[SMTP MOCK] Routing to: " + to);
            return;
        }

        // Logic for Production (Requires javax.mail jar):
        /*
         * Properties props = new Properties();
         * props.put("mail.smtp.auth", "true");
         * props.put("mail.smtp.starttls.enable", "true");
         * props.put("mail.smtp.host", "smtp.gmail.com");
         * props.put("mail.smtp.port", "587");
         * 
         * Session session = Session.getInstance(props, new Authenticator() {
         * protected PasswordAuthentication getPasswordAuthentication() {
         * return new PasswordAuthentication(senderEmail, senderPass);
         * }
         * });
         * 
         * try {
         * Message message = new MimeMessage(session);
         * message.setFrom(new InternetAddress(senderEmail));
         * message.setRecipients(Message.RecipientType.TO, InternetAddress.parse(to));
         * message.setSubject(subject);
         * message.setText(body);
         * Transport.send(message);
         * System.out.println("[SMTP] Email sent successfully to " + to);
         * } catch (MessagingException e) {
         * System.err.println("[SMTP Error] Failed to send email: " + e.getMessage());
         * }
         */
    }
}
