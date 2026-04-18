package com.example.query.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.math.BigDecimal;

@JsonIgnoreProperties(ignoreUnknown = true)
public class ProductEventWrapper {
    public String eventType;
    public Payload payload;

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class Payload {
        public Integer id;
        public String name;
        public String category;
        public BigDecimal price;

        public String getCategory() { return category; }
    }
}