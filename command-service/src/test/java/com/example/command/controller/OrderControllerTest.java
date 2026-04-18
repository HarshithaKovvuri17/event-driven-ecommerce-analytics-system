package com.example.command.controller;

import com.example.command.domain.Order;
import com.example.command.dto.OrderRequest;
import com.example.command.service.OrderService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.util.List;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(OrderController.class)
class OrderControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private OrderService orderService;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void createOrder_ShouldReturnCreatedWithSuccessMessage() throws Exception {
        OrderRequest request = new OrderRequest();
        request.setCustomerId(101L);
        OrderRequest.OrderItemRequest item = new OrderRequest.OrderItemRequest();
        item.setProductId(1L);
        item.setQuantity(2);
        item.setPrice(100.0);
        request.setItems(List.of(item));

        Order order = new Order();
        order.setId(1);
        order.setCustomerId(101);
        order.setStatus("CREATED");

        when(orderService.createOrder(any(Order.class))).thenReturn(order);

        mockMvc.perform(post("/api/orders")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.message").value("✅ Order event sent successfully"))
                .andExpect(jsonPath("$.data.id").value(1))
                .andExpect(jsonPath("$.data.status").value("CREATED"));
    }

    @Test
    void updateOrderStatus_ShouldReturnOkWithSuccessMessage() throws Exception {
        Integer orderId = 1;
        OrderController.StatusUpdateRequest request = new OrderController.StatusUpdateRequest();
        request.setStatus("PAID");

        Order updatedOrder = new Order();
        updatedOrder.setId(orderId);
        updatedOrder.setStatus("PAID");

        when(orderService.updateOrderStatus(eq(orderId), eq("PAID"))).thenReturn(updatedOrder);

        mockMvc.perform(put("/api/orders/{orderId}/status", orderId)
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.message").value("✅ Order status updated successfully"))
                .andExpect(jsonPath("$.data.status").value("PAID"));

    }
}
