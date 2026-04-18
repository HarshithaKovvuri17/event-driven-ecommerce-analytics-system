package com.example.command.service;

import com.example.command.domain.Order;
import com.example.command.repository.OrderRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.kafka.core.KafkaTemplate;

import java.util.ArrayList;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class OrderServiceTest {

    @Mock
    private OrderRepository orderRepository;

    @Mock
    private KafkaTemplate<String, Object> kafkaTemplate;

    @InjectMocks
    private OrderService orderService;

    @Test
    void createOrder_ShouldSaveAndPublishEvent() {
        // Given
        Order order = new Order();
        order.setCustomerId(101);
        order.setItems(new ArrayList<>());

        Order savedOrder = new Order();
        savedOrder.setId(1);
        savedOrder.setCustomerId(101);
        savedOrder.setItems(new ArrayList<>());
        savedOrder.setStatus("CREATED");

        when(orderRepository.save(any(Order.class))).thenReturn(savedOrder);

        // When
        Order result = orderService.createOrder(order);

        // Then
        assertThat(result.getStatus()).isEqualTo("CREATED");
        assertThat(result.getId()).isEqualTo(1);
        verify(orderRepository).save(any(Order.class));
        verify(kafkaTemplate).send(eq("order-events"), eq("1"), any());
    }

    @Test
    void updateOrderStatus_ShouldUpdateAndPublishEvent() {
        // Given
        Integer orderId = 1;
        String newStatus = "PAID";
        Order existingOrder = new Order();
        existingOrder.setId(orderId);
        existingOrder.setStatus("CREATED");

        when(orderRepository.findById(orderId)).thenReturn(Optional.of(existingOrder));
        when(orderRepository.save(any(Order.class))).thenReturn(existingOrder);

        // When
        Order result = orderService.updateOrderStatus(orderId, newStatus);

        // Then
        assertThat(result.getStatus()).isEqualTo("PAID");
        verify(orderRepository).findById(orderId);
        verify(orderRepository).save(existingOrder);
        verify(kafkaTemplate).send(eq("order-events"), eq("1"), any());
    }
}
