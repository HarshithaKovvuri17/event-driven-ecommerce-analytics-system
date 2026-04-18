package com.example.query.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public class OrderEvent {
    public String eventType;
    public Payload payload;

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class Payload {
        public Integer id;
        public Integer customerId;
        public String status;
        public List<OrderItem> items;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class OrderItem {
        public Integer productId;
        public Integer quantity;
        public Double price;
        public String category; // Enriched during join
    }
}
