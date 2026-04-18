package com.example.command.event;

import java.math.BigDecimal;

public class ProductUpdatedEvent {

    private String eventType = "ProductUpdated";
    private Payload payload;

    public ProductUpdatedEvent() {}

    public ProductUpdatedEvent(Long id, String name, String category, BigDecimal price) {
        this.payload = new Payload(id, name, category, price);
    }

    public String getEventType() {
        return eventType;
    }

    public Payload getPayload() {
        return payload;
    }

    public static class Payload {
        public Long id;
        public String name;
        public String category;
        public BigDecimal price;

        public Payload() {}

        public Payload(Long id, String name, String category, BigDecimal price) {
            this.id = id;
            this.name = name;
            this.category = category;
            this.price = price;
        }
    }
}