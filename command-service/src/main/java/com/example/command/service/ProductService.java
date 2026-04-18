package com.example.command.service;

import com.example.command.domain.Product;
import com.example.command.event.ProductCreatedEvent;
import com.example.command.repository.ProductRepository;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ProductService {

    private final ProductRepository productRepository;
    private final KafkaTemplate<String, Object> kafkaTemplate;

    public ProductService(ProductRepository productRepository, KafkaTemplate<String, Object> kafkaTemplate) {
        this.productRepository = productRepository;
        this.kafkaTemplate = kafkaTemplate;
    }

    @Transactional
    public Product createProduct(Product product) {
        Product savedProduct = productRepository.save(product);
        
        // Publish event
        ProductCreatedEvent event = new ProductCreatedEvent(
            savedProduct.getId(),
            savedProduct.getName(),
            savedProduct.getCategory(),
            savedProduct.getPrice()
        );
        
        kafkaTemplate.send("product-events", String.valueOf(savedProduct.getId()), event);
        
        return savedProduct;
    }
}
