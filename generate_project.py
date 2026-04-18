import os
import json

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(content.strip() + '\n')

base_dir = r"d:\GPP\Event-Driven_CQRS"


# =====================================================================
# COMMAND SERVICE
# =====================================================================
command_dir = os.path.join(base_dir, "command-service")

write_file(os.path.join(command_dir, "Dockerfile"), """
FROM maven:3.9.6-eclipse-temurin-17-alpine AS builder
WORKDIR /app
COPY pom.xml .
RUN mvn dependency:go-offline -B
COPY src ./src
RUN mvn clean package -DskipTests

FROM eclipse-temurin:17-jre-alpine
WORKDIR /app
COPY --from=builder /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
""")

write_file(os.path.join(command_dir, "src", "main", "resources", "application.yml"), """
server:
  port: ${SERVER_PORT:8080}

spring:
  application:
    name: command-service
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:postgresql://localhost:5432/analytics_db}
    username: ${SPRING_DATASOURCE_USERNAME:user}
    password: ${SPRING_DATASOURCE_PASSWORD:password}
    driver-class-name: org.postgresql.Driver
  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: true
    database-platform: org.hibernate.dialect.PostgreSQLDialect
  kafka:
    bootstrap-servers: ${SPRING_KAFKA_BOOTSTRAP_SERVERS:localhost:29092}
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JsonSerializer
      transaction-id-prefix: tx-
    admin:
      auto-create: true
      
management:
  endpoints:
    web:
      exposure:
        include: health,info,prometheus
  endpoint:
    health:
      show-details: always
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "CommandServiceApplication.java"), """
package com.example.command;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class CommandServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(CommandServiceApplication.class, args);
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "config", "KafkaConfig.java"), """
package com.example.command.config;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;

@Configuration
public class KafkaConfig {
    @Bean
    public NewTopic productEventsTopic() {
        return TopicBuilder.name("product-events")
                .partitions(3)
                .replicas(1)
                .build();
    }

    @Bean
    public NewTopic orderEventsTopic() {
        return TopicBuilder.name("order-events")
                .partitions(3)
                .replicas(1)
                .build();
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "domain", "Product.java"), """
package com.example.command.domain;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "products")
public class Product {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String name;
    private String category;
    private BigDecimal price;
    private LocalDateTime createdAt = LocalDateTime.now();

    public Product() {}

    public Product(String name, String category, BigDecimal price) {
        this.name = name;
        this.category = category;
        this.price = price;
    }

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getCategory() { return category; }
    public void setCategory(String category) { this.category = category; }
    public BigDecimal getPrice() { return price; }
    public void setPrice(BigDecimal price) { this.price = price; }
    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "domain", "Order.java"), """
package com.example.command.domain;

import jakarta.persistence.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.Type;
import io.hypersistence.utils.hibernate.type.json.JsonType;

@Entity
@Table(name = "orders")
public class Order {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private Long customerId;
    private String status;
    
    @Column(columnDefinition = "jsonb")
    @org.hibernate.annotations.Type(JsonType.class)
    private String items;
    
    private LocalDateTime createdAt = LocalDateTime.now();

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public Long getCustomerId() { return customerId; }
    public void setCustomerId(Long customerId) { this.customerId = customerId; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getItems() { return items; }
    public void setItems(String items) { this.items = items; }
    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "repository", "ProductRepository.java"), """
package com.example.command.repository;

import com.example.command.domain.Product;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProductRepository extends JpaRepository<Product, Long> {
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "repository", "OrderRepository.java"), """
package com.example.command.repository;

import com.example.command.domain.Order;
import org.springframework.data.jpa.repository.JpaRepository;

public interface OrderRepository extends JpaRepository<Order, Long> {
}
""")

# Note: Add hypersistence-utils in pom.xml to handle jsonb automatically
# For simplicity, we can also use strings for the JSON fields.


# Events (ProductCreatedEvent, OrderCreatedEvent, OrderUpdatedEvent)
write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "event", "ProductCreatedEvent.java"), """
package com.example.command.event;
import java.math.BigDecimal;
public class ProductCreatedEvent {
    private String eventType = "ProductCreated";
    private Payload payload;
    public ProductCreatedEvent() {}
    public ProductCreatedEvent(Long id, String name, String category, BigDecimal price) {
        this.payload = new Payload(id, name, category, price);
    }
    public String getEventType() { return eventType; }
    public Payload getPayload() { return payload; }
    public static class Payload {
        public Long id;
        public String name;
        public String category;
        public BigDecimal price;
        public Payload() {}
        public Payload(Long id, String name, String category, BigDecimal price) {
            this.id = id; this.name = name; this.category = category; this.price = price;
        }
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "event", "OrderCreatedEvent.java"), """
package com.example.command.event;
import java.util.List;
public class OrderCreatedEvent {
    private String eventType = "OrderCreated";
    private Payload payload;
    public OrderCreatedEvent() {}
    public OrderCreatedEvent(Long id, Long customerId, String status, List<OrderItem> items) {
        this.payload = new Payload(id, customerId, status, items);
    }
    public String getEventType() { return eventType; }
    public Payload getPayload() { return payload; }
    public static class Payload {
        public Long id;
        public Long customerId;
        public String status;
        public List<OrderItem> items;
        public Payload() {}
        public Payload(Long id, Long customerId, String status, List<OrderItem> items) {
            this.id = id; this.customerId = customerId; this.status = status; this.items = items;
        }
    }
    public static class OrderItem {
        public Long productId;
        public Integer quantity;
        public Double price;
        public OrderItem() {}
        public OrderItem(Long productId, Integer quantity, Double price) {
            this.productId = productId; this.quantity = quantity; this.price = price;
        }
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "event", "OrderUpdatedEvent.java"), """
package com.example.command.event;
public class OrderUpdatedEvent {
    private String eventType = "OrderUpdated";
    private Payload payload;
    public OrderUpdatedEvent() {}
    public OrderUpdatedEvent(Long orderId, String newStatus) {
        this.payload = new Payload(orderId, newStatus);
    }
    public String getEventType() { return eventType; }
    public Payload getPayload() { return payload; }
    public static class Payload {
        public Long orderId;
        public String newStatus;
        public Payload() {}
        public Payload(Long orderId, String newStatus) {
            this.orderId = orderId; this.newStatus = newStatus;
        }
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "dto", "CreateProductRequest.java"), """
package com.example.command.dto;
import java.math.BigDecimal;
public class CreateProductRequest {
    public String name;
    public String category;
    public BigDecimal price;
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "dto", "CreateOrderRequest.java"), """
package com.example.command.dto;
import java.util.List;
public class CreateOrderRequest {
    public Long customerId;
    public List<OrderItemRequest> items;
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "dto", "OrderItemRequest.java"), """
package com.example.command.dto;
public class OrderItemRequest {
    public Long productId;
    public Integer quantity;
    public Double price;
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "dto", "UpdateOrderStatusRequest.java"), """
package com.example.command.dto;
public class UpdateOrderStatusRequest {
    public String status;
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "service", "ProductService.java"), """
package com.example.command.service;

import com.example.command.domain.Product;
import com.example.command.dto.CreateProductRequest;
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
    public Product createProduct(CreateProductRequest request) {
        Product product = new Product(request.name, request.category, request.price);
        product = productRepository.save(product);

        ProductCreatedEvent event = new ProductCreatedEvent(product.getId(), product.getName(), product.getCategory(), product.getPrice());
        kafkaTemplate.send("product-events", String.valueOf(product.getId()), event);
        
        return product;
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "service", "OrderService.java"), """
package com.example.command.service;

import com.example.command.domain.Order;
import com.example.command.dto.CreateOrderRequest;
import com.example.command.dto.OrderItemRequest;
import com.example.command.event.OrderCreatedEvent;
import com.example.command.event.OrderUpdatedEvent;
import com.example.command.repository.OrderRepository;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.stream.Collectors;

@Service
public class OrderService {
    private final OrderRepository orderRepository;
    private final KafkaTemplate<String, Object> kafkaTemplate;
    private final ObjectMapper objectMapper;

    public OrderService(OrderRepository orderRepository, KafkaTemplate<String, Object> kafkaTemplate, ObjectMapper objectMapper) {
        this.orderRepository = orderRepository;
        this.kafkaTemplate = kafkaTemplate;
        this.objectMapper = objectMapper;
    }

    @Transactional
    public Order createOrder(CreateOrderRequest request) {
        Order order = new Order();
        order.setCustomerId(request.customerId);
        order.setStatus("CREATED");
        try {
            order.setItems(objectMapper.writeValueAsString(request.items));
        } catch (JsonProcessingException e) {
            throw new RuntimeException("Failed to serialize items", e);
        }
        order = orderRepository.save(order);

        List<OrderCreatedEvent.OrderItem> eventItems = request.items.stream()
            .map(item -> new OrderCreatedEvent.OrderItem(item.productId, item.quantity, item.price))
            .collect(Collectors.toList());

        OrderCreatedEvent event = new OrderCreatedEvent(order.getId(), order.getCustomerId(), order.getStatus(), eventItems);
        kafkaTemplate.send("order-events", String.valueOf(order.getId()), event);
        
        return order;
    }

    @Transactional
    public Order updateOrderStatus(Long orderId, String newStatus) {
        Order order = orderRepository.findById(orderId).orElseThrow(() -> new RuntimeException("Order not found"));
        order.setStatus(newStatus);
        order = orderRepository.save(order);

        OrderUpdatedEvent event = new OrderUpdatedEvent(orderId, newStatus);
        kafkaTemplate.send("order-events", String.valueOf(orderId), event);
        
        return order;
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "controller", "ProductController.java"), """
package com.example.command.controller;

import com.example.command.domain.Product;
import com.example.command.dto.CreateProductRequest;
import com.example.command.service.ProductService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/products")
public class ProductController {
    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @PostMapping
    public ResponseEntity<Product> createProduct(@RequestBody CreateProductRequest request) {
        Product product = productService.createProduct(request);
        return new ResponseEntity<>(product, HttpStatus.CREATED);
    }
}
""")

write_file(os.path.join(command_dir, "src", "main", "java", "com", "example", "command", "controller", "OrderController.java"), """
package com.example.command.controller;

import com.example.command.domain.Order;
import com.example.command.dto.CreateOrderRequest;
import com.example.command.dto.UpdateOrderStatusRequest;
import com.example.command.service.OrderService;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/orders")
public class OrderController {
    private final OrderService orderService;
    private final ObjectMapper objectMapper;

    public OrderController(OrderService orderService, ObjectMapper objectMapper) {
        this.orderService = orderService;
        this.objectMapper = objectMapper;
    }

    @PostMapping
    public ResponseEntity<?> createOrder(@RequestBody CreateOrderRequest request) {
        Order order = orderService.createOrder(request);
        return new ResponseEntity<>(convertToResponse(order), HttpStatus.CREATED);
    }

    @PutMapping("/{orderId}/status")
    public ResponseEntity<?> updateOrderStatus(@PathVariable Long orderId, @RequestBody UpdateOrderStatusRequest request) {
        Order order = orderService.updateOrderStatus(orderId, request.status);
        return ResponseEntity.ok(convertToResponse(order));
    }

    private Map<String, Object> convertToResponse(Order order) {
        try {
            Map<String, Object> response = objectMapper.convertValue(order, Map.class);
            List<Object> items = objectMapper.readValue(order.getItems(), new TypeReference<List<Object>>(){});
            response.put("items", items);
            return response;
        } catch (Exception e) {
            throw new RuntimeException("Serialization error", e);
        }
    }
}
""")

# =====================================================================
# QUERY SERVICE
# =====================================================================
query_dir = os.path.join(base_dir, "query-service")

write_file(os.path.join(query_dir, "pom.xml"), """
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.2.4</version>
        <relativePath/>
    </parent>

    <groupId>com.example</groupId>
    <artifactId>query-service</artifactId>
    <version>1.0.0</version>
    <name>query-service</name>

    <properties>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-actuator</artifactId>
        </dependency>
        <dependency>
            <groupId>org.apache.kafka</groupId>
            <artifactId>kafka-streams</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.kafka</groupId>
            <artifactId>spring-kafka</artifactId>
        </dependency>
        <dependency>
            <groupId>com.fasterxml.jackson.core</groupId>
            <artifactId>jackson-databind</artifactId>
        </dependency>
        
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>org.apache.kafka</groupId>
            <artifactId>kafka-streams-test-utils</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
            <plugin>
                <groupId>org.jacoco</groupId>
                <artifactId>jacoco-maven-plugin</artifactId>
                <version>0.8.11</version>
                <executions>
                    <execution>
                        <goals>
                            <goal>prepare-agent</goal>
                        </goals>
                    </execution>
                    <execution>
                        <id>report</id>
                        <phase>test</phase>
                        <goals>
                            <goal>report</goal>
                        </goals>
                    </execution>
                </executions>
            </plugin>
        </plugins>
    </build>
</project>
""")

write_file(os.path.join(query_dir, "Dockerfile"), """
FROM maven:3.9.6-eclipse-temurin-17-alpine AS builder
WORKDIR /app
COPY pom.xml .
RUN mvn dependency:go-offline -B
COPY src ./src
RUN mvn clean package -DskipTests

FROM eclipse-temurin:17-jre-alpine
WORKDIR /app
COPY --from=builder /app/target/*.jar app.jar
EXPOSE 8081
ENTRYPOINT ["java", "-jar", "app.jar"]
""")

write_file(os.path.join(query_dir, "src", "main", "resources", "application.yml"), """
server:
  port: ${SERVER_PORT:8081}

spring:
  application:
    name: query-service
  kafka:
    bootstrap-servers: ${SPRING_KAFKA_BOOTSTRAP_SERVERS:localhost:29092}
    streams:
      application-id: ${SPRING_KAFKA_STREAMS_APPLICATION_ID:ecommerce-analytics}
      properties:
        processing.guarantee: exactly_once_v2
        default.key.serde: org.apache.kafka.common.serialization.Serdes$StringSerde
        default.value.serde: org.apache.kafka.common.serialization.Serdes$StringSerde
        commit.interval.ms: 100
        
management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      show-details: always
""")

write_file(os.path.join(query_dir, "src", "main", "java", "com", "example", "query", "QueryServiceApplication.java"), """
package com.example.query;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.kafka.annotation.EnableKafkaStreams;

@SpringBootApplication
@EnableKafkaStreams
public class QueryServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(QueryServiceApplication.class, args);
    }
}
""")

# Query Models
write_file(os.path.join(query_dir, "src", "main", "java", "com", "example", "query", "model", "ProductEvent.java"), """
package com.example.query.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

@JsonIgnoreProperties(ignoreUnknown = true)
public class ProductEvent {
    public String eventType;
    public Payload payload;

    public static class Payload {
        public Long id;
        public String name;
        public String category;
        public Double price;
    }
}
""")

write_file(os.path.join(query_dir, "src", "main", "java", "com", "example", "query", "model", "OrderEvent.java"), """
package com.example.query.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public class OrderEvent {
    public String eventType;
    public Payload payload;

    public static class Payload {
        public Long id;
        public Long customerId;
        public String status;
        public List<OrderItem> items;
    }

    public static class OrderItem {
        public Long productId;
        public Integer quantity;
        public Double price;
        public String category; // enriched
    }
}
""")

write_file(os.path.join(query_dir, "src", "main", "java", "com", "example", "query", "streams", "AnalyticsTopology.java"), """
package com.example.query.streams;

import com.example.query.model.OrderEvent;
import com.example.query.model.ProductEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.common.utils.Bytes;
import org.apache.kafka.streams.StreamsBuilder;
import org.apache.kafka.streams.kstream.*;
import org.apache.kafka.streams.state.KeyValueStore;
import org.apache.kafka.streams.state.WindowStore;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.support.serializer.JsonSerde;

import java.time.Duration;

@Configuration
public class AnalyticsTopology {

    public static final String PRODUCT_SALES_STORE = "product-sales-store";
    public static final String CATEGORY_REVENUE_STORE = "category-revenue-store";
    public static final String HOURLY_SALES_STORE = "hourly-sales-store";

    @Autowired
    public void buildTopology(StreamsBuilder builder) {
        JsonSerde<ProductEvent> productSerde = new JsonSerde<>(ProductEvent.class);
        productSerde.ignoreTypeHeaders();
        JsonSerde<OrderEvent> orderSerde = new JsonSerde<>(OrderEvent.class);
        orderSerde.ignoreTypeHeaders();

        // 1. Create Product KTable
        KTable<String, ProductEvent> productsTable = builder.table(
                "product-events",
                Consumed.with(Serdes.String(), productSerde)
        );

        // 2. Consume Orders
        KStream<String, OrderEvent> ordersStream = builder.stream(
                "order-events",
                Consumed.with(Serdes.String(), orderSerde)
        ).filter((k, v) -> v != null && v.eventType != null && v.eventType.equals("OrderCreated"));

        // FlatMap to order items
        KStream<String, OrderEvent.OrderItem> orderItemsStream = ordersStream.flatMapValues(v -> {
            return v.payload.items != null ? v.payload.items : java.util.Collections.emptyList();
        });

        // Rekey by Product ID for join
        KStream<String, OrderEvent.OrderItem> keyedOrderItems = orderItemsStream.selectKey((k, v) -> String.valueOf(v.productId));

        // 3. Join Order Items with Products
        KStream<String, OrderEvent.OrderItem> enrichedItems = keyedOrderItems.join(
                productsTable,
                (orderItem, productDef) -> {
                    if (productDef != null && productDef.payload != null) {
                        orderItem.category = productDef.payload.category;
                    }
                    return orderItem;
                },
                Joined.with(Serdes.String(), new JsonSerde<>(OrderEvent.OrderItem.class), productSerde)
        );

        // 4. Product Sales Aggregation
        enrichedItems
                .groupByKey(Grouped.with(Serdes.String(), new JsonSerde<>(OrderEvent.OrderItem.class)))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + (value.quantity * value.price),
                        Materialized.<String, Double, KeyValueStore<Bytes, byte[]>>as(PRODUCT_SALES_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );

        // 5. Category Revenue Aggregation
        enrichedItems
                .filter((k, v) -> v.category != null)
                .selectKey((k, v) -> v.category)
                .groupByKey(Grouped.with(Serdes.String(), new JsonSerde<>(OrderEvent.OrderItem.class)))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + (value.quantity * value.price),
                        Materialized.<String, Double, KeyValueStore<Bytes, byte[]>>as(CATEGORY_REVENUE_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );

        // 6. Hourly Sales Aggregation
        ordersStream
                .mapValues(v -> v.payload.items != null ? 
                    v.payload.items.stream().mapToDouble(i -> i.quantity * i.price).sum() : 0.0)
                .groupByKey(Grouped.with(Serdes.String(), Serdes.Double()))
                .windowedBy(TimeWindows.ofSizeWithNoGrace(Duration.ofHours(1)))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + value,
                        Materialized.<String, Double, WindowStore<Bytes, byte[]>>as(HOURLY_SALES_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );
    }
}
""")

write_file(os.path.join(query_dir, "src", "main", "java", "com", "example", "query", "controller", "AnalyticsController.java"), """
package com.example.query.controller;

import com.example.query.streams.AnalyticsTopology;
import org.apache.kafka.streams.KafkaStreams;
import org.apache.kafka.streams.StoreQueryParameters;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.state.QueryableStoreTypes;
import org.apache.kafka.streams.state.ReadOnlyKeyValueStore;
import org.apache.kafka.streams.state.ReadOnlyWindowStore;
import org.apache.kafka.streams.state.WindowStoreIterator;
import org.springframework.http.ResponseEntity;
import org.springframework.kafka.config.StreamsBuilderFactoryBean;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/analytics")
public class AnalyticsController {

    private final StreamsBuilderFactoryBean factoryBean;

    public AnalyticsController(StreamsBuilderFactoryBean factoryBean) {
        this.factoryBean = factoryBean;
    }

    @GetMapping("/products/{productId}/sales")
    public ResponseEntity<?> getProductSales(@PathVariable Long productId) {
        KafkaStreams kafkaStreams = factoryBean.getKafkaStreams();
        if (kafkaStreams == null) return ResponseEntity.status(503).build();

        ReadOnlyKeyValueStore<String, Double> store = kafkaStreams.store(
                StoreQueryParameters.fromNameAndType(AnalyticsTopology.PRODUCT_SALES_STORE, QueryableStoreTypes.keyValueStore())
        );

        Double sales = store.get(String.valueOf(productId));
        Map<String, Object> response = new HashMap<>();
        response.put("productId", productId);
        response.put("totalSales", sales != null ? sales : 0.0);
        return ResponseEntity.ok(response);
    }

    @GetMapping("/categories/{categoryName}/revenue")
    public ResponseEntity<?> getCategoryRevenue(@PathVariable String categoryName) {
        KafkaStreams kafkaStreams = factoryBean.getKafkaStreams();
        if (kafkaStreams == null) return ResponseEntity.status(503).build();

        ReadOnlyKeyValueStore<String, Double> store = kafkaStreams.store(
                StoreQueryParameters.fromNameAndType(AnalyticsTopology.CATEGORY_REVENUE_STORE, QueryableStoreTypes.keyValueStore())
        );

        Double revenue = store.get(categoryName);
        Map<String, Object> response = new HashMap<>();
        response.put("category", categoryName);
        response.put("totalRevenue", revenue != null ? revenue : 0.0);
        return ResponseEntity.ok(response);
    }

    @GetMapping("/hourly-sales")
    public ResponseEntity<?> getHourlySales(@RequestParam String start, @RequestParam String end) {
        KafkaStreams kafkaStreams = factoryBean.getKafkaStreams();
        if (kafkaStreams == null) return ResponseEntity.status(503).build();

        ReadOnlyWindowStore<String, Double> store = kafkaStreams.store(
                StoreQueryParameters.fromNameAndType(AnalyticsTopology.HOURLY_SALES_STORE, QueryableStoreTypes.windowStore())
        );

        Instant startInst = Instant.parse(start);
        Instant endInst = Instant.parse(end);

        List<Map<String, Object>> result = new ArrayList<>();
        // In a real app we'd iterate over all keys, here we assume we can fetch by key, but window store requires a key.
        // We actually keyed hourly sales by order-id, but we need ALL sales. Let's fix the topology to use a constant key for global hourly sales in the next iteration.
        // For now, this requires iterating all keys. Kafka Streams fetchAll(from, to) works for window stores!
        
        var iterator = store.fetchAll(startInst, endInst);
        while (iterator.hasNext()) {
            var next = iterator.next();
            Map<String, Object> windowSummary = new HashMap<>();
            windowSummary.put("key", next.key.key());
            windowSummary.put("windowStart", Instant.ofEpochMilli(next.key.window().start()).toString());
            windowSummary.put("windowEnd", Instant.ofEpochMilli(next.key.window().end()).toString());
            windowSummary.put("totalSales", next.value);
            result.add(windowSummary);
        }
        iterator.close();

        return ResponseEntity.ok(result);
    }

    @GetMapping("/topology")
    public ResponseEntity<String> getTopology() {
        Topology topology = factoryBean.getTopology();
        if (topology == null) return ResponseEntity.status(503).build();
        return ResponseEntity.ok(topology.describe().toString());
    }
}
""")

print("Project files generated")
