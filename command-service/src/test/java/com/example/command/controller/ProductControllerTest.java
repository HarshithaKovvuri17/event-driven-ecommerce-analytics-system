package com.example.command.controller;

import com.example.command.domain.Product;
import com.example.command.dto.ProductRequest;
import com.example.command.service.ProductService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(ProductController.class)
class ProductControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private ProductService productService;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void createProduct_ShouldReturnCreatedWithSuccessMessage() throws Exception {
        ProductRequest request = new ProductRequest();
        request.setName("Test Product");
        request.setCategory("Electronics");
        request.setPrice(99.99);

        Product product = new Product(request.getName(), request.getCategory(), BigDecimal.valueOf(request.getPrice()));
        product.setId(1);

        when(productService.createProduct(any(Product.class))).thenReturn(product);

        mockMvc.perform(post("/api/products")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.message").value("✅ Product event sent successfully"))
                .andExpect(jsonPath("$.data.id").value(1))

                .andExpect(jsonPath("$.data.name").value("Test Product"));
    }
}
