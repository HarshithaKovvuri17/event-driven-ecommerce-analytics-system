package com.example.command.event;

import java.math.BigDecimal;

public class ProductCreatedEvent {
    private String eventType = "ProductCreated";
    private Payload payload;

    public ProductCreatedEvent() {}

    public ProductCreatedEvent(Integer id, String name, String category, BigDecimal price) {
        this.payload = new Payload(id, name, category, price);
    }

    public String getEventType() { return eventType; }
    public Payload getPayload() { return payload; }

    public static class Payload {
        private Integer id;
        private String name;
        private String category;
        private BigDecimal price;

        public Payload() {}
        public Payload(Integer id, String name, String category, BigDecimal price) {
            this.id = id;
            this.name = name;
            this.category = category;
            this.price = price;
        }

        public Integer getId() { return id; }
        public String getName() { return name; }
        public String getCategory() { return category; }
        public BigDecimal getPrice() { return price; }
    }
}