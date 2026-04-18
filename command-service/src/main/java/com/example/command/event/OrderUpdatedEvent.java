package com.example.command.event;

public class OrderUpdatedEvent {
    private String eventType = "OrderUpdated";
    private Payload payload;

    public OrderUpdatedEvent() {}

    public OrderUpdatedEvent(Integer orderId, String newStatus) {
        this.payload = new Payload(orderId, newStatus);
    }

    public String getEventType() { return eventType; }
    public Payload getPayload() { return payload; }

    public static class Payload {
        private Integer orderId;
        private String newStatus;

        public Payload() {}
        public Payload(Integer orderId, String newStatus) {
            this.orderId = orderId;
            this.newStatus = newStatus;
        }

        public Integer getOrderId() { return orderId; }
        public String getNewStatus() { return newStatus; }
    }
}
