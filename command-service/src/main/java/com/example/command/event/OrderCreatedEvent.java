package com.example.command.event;

import com.example.command.domain.Order;
import java.util.List;

public class OrderCreatedEvent {
    private String eventType = "OrderCreated";
    private Order payload;

    public OrderCreatedEvent() {}

    public OrderCreatedEvent(Order order) {
        this.payload = order;
    }

    public String getEventType() { return eventType; }
    public Order getPayload() { return payload; }
}