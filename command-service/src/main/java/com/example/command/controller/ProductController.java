package com.example.command.controller;

import com.example.command.domain.Product;
import com.example.command.dto.ApiResponse;
import com.example.command.dto.ProductRequest;
import com.example.command.service.ProductService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;

@RestController
@RequestMapping("/api/products")
public class ProductController {

    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @PostMapping
    public ResponseEntity<ApiResponse<Product>> createProduct(@RequestBody ProductRequest request) {
        Product product = new Product(
            request.getName(),
            request.getCategory(),
            BigDecimal.valueOf(request.getPrice())
        );
        
        Product createdProduct = productService.createProduct(product);
        ApiResponse<Product> response = new ApiResponse<>("✅ Product event sent successfully", createdProduct);
        return new ResponseEntity<>(response, HttpStatus.CREATED);

    }
}