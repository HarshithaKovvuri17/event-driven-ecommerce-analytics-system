package com.example.command.event;

public class ProductDeletedEvent {

    private String eventType = "ProductDeleted";
    private Payload payload;

    public ProductDeletedEvent() {}

    public ProductDeletedEvent(Long id) {
        this.payload = new Payload(id);
    }

    public String getEventType() {
        return eventType;
    }

    public Payload getPayload() {
        return payload;
    }

    public static class Payload {
        public Long id;

        public Payload() {}

        public Payload(Long id) {
            this.id = id;
        }
    }
}