package com.example.command.service;

import com.example.command.domain.Order;
import com.example.command.event.OrderCreatedEvent;
import com.example.command.event.OrderUpdatedEvent;
import com.example.command.repository.OrderRepository;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Optional;

@Service
public class OrderService {

    private final OrderRepository orderRepository;
    private final KafkaTemplate<String, Object> kafkaTemplate;

    public OrderService(OrderRepository orderRepository, KafkaTemplate<String, Object> kafkaTemplate) {
        this.orderRepository = orderRepository;
        this.kafkaTemplate = kafkaTemplate;
    }

    @Transactional
    public Order createOrder(Order order) {
        order.setStatus("CREATED");
        Order savedOrder = orderRepository.save(order);
        
        // Publish event
        OrderCreatedEvent event = new OrderCreatedEvent(savedOrder);
        kafkaTemplate.send("order-events", String.valueOf(savedOrder.getId()), event);
        
        return savedOrder;
    }

    @Transactional
    public Order updateOrderStatus(Integer orderId, String newStatus) {
        Optional<Order> orderOptional = orderRepository.findById(orderId);
        if (orderOptional.isPresent()) {
            Order order = orderOptional.get();
            order.setStatus(newStatus);
            Order updatedOrder = orderRepository.save(order);
            
            // Publish event
            OrderUpdatedEvent event = new OrderUpdatedEvent(orderId, newStatus);
            kafkaTemplate.send("order-events", String.valueOf(orderId), event);
            
            return updatedOrder;
        }
        throw new RuntimeException("Order not found with id: " + orderId);
    }
}
