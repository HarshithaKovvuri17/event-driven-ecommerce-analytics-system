package com.example.command.controller;

import com.example.command.domain.Order;
import com.example.command.dto.ApiResponse;
import com.example.command.dto.OrderRequest;
import com.example.command.service.OrderService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping
    public ResponseEntity<ApiResponse<Order>> createOrder(@RequestBody OrderRequest request) {
        Order order = new Order();
        order.setCustomerId(request.getCustomerId().intValue());
        
        List<Order.OrderItem> items = request.getItems().stream()
            .map(item -> new Order.OrderItem(
                item.getProductId().intValue(),
                item.getQuantity(),
                item.getPrice()
            ))
            .collect(Collectors.toList());
            
        order.setItems(items);
        
        Order createdOrder = orderService.createOrder(order);
        ApiResponse<Order> response = new ApiResponse<>("✅ Order event sent successfully", createdOrder);
        return new ResponseEntity<>(response, HttpStatus.CREATED);
    }

    @PutMapping("/{orderId}/status")
    public ResponseEntity<ApiResponse<Order>> updateOrderStatus(@PathVariable Integer orderId, @RequestBody StatusUpdateRequest request) {
        Order updatedOrder = orderService.updateOrderStatus(orderId, request.getStatus());
        ApiResponse<Order> response = new ApiResponse<>("✅ Order status updated successfully", updatedOrder);
        return ResponseEntity.ok(response);
    }


    public static class StatusUpdateRequest {
        private String status;
        public String getStatus() { return status; }
        public void setStatus(String status) { this.status = status; }
    }
}