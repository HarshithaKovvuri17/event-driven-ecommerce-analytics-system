package com.example.command.service;

import com.example.command.domain.Product;
import com.example.command.repository.ProductRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.kafka.core.KafkaTemplate;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class ProductServiceTest {

    @Mock
    private ProductRepository productRepository;

    @Mock
    private KafkaTemplate<String, Object> kafkaTemplate;

    @InjectMocks
    private ProductService productService;

    @Test
    void createProduct_ShouldSaveAndPublishEvent() {
        // Given
        Product product = new Product("Test Product", "Electronics", new BigDecimal("99.99"));
        Product savedProduct = new Product("Test Product", "Electronics", new BigDecimal("99.99"));
        savedProduct.setId(1);

        when(productRepository.save(any(Product.class))).thenReturn(savedProduct);

        // When
        Product result = productService.createProduct(product);

        // Then
        assertThat(result.getId()).isEqualTo(1);
        assertThat(result.getName()).isEqualTo("Test Product");
        
        verify(productRepository).save(any(Product.class));
        verify(kafkaTemplate).send(eq("product-events"), eq("1"), any());
    }
}
