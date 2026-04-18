# 🚀 Event-Driven CQRS E-Commerce Analytics System

A **production-ready backend system** built using:

* ✅ CQRS (Command Query Responsibility Segregation)
* ✅ Event-Driven Architecture
* ✅ Apache Kafka & Kafka Streams
* ✅ Spring Boot Microservices

---

# 📌 1. Overview

This project separates:

### 🟢 Command Service (Write Side)

* Handles product & order creation
* Stores data in PostgreSQL
* Publishes events to Kafka

### 🔵 Query Service (Read Side)

* Consumes Kafka events
* Processes data using Kafka Streams
* Builds real-time analytics
* Exposes fast read APIs

---

# 🏗️ 2. System Architecture

```id="arch1"
        ┌───────────────┐
        │    Client     │
        └──────┬────────┘
               │
               ▼
     ┌────────────────────┐
     │  Command Service   │ (Port 8080)
     └────────┬───────────┘
              │
     (Publish Events)
              │
              ▼
        ┌────────────┐
        │   Kafka    │
        └────┬───────┘
             │
     (Consume Events)
             │
             ▼
     ┌────────────────────┐
     │   Query Service    │ (Port 8081)
     └────────┬───────────┘
              │
              ▼
      📊 Analytics APIs
```

---

# 🧰 3. Tech Stack

### Backend

* ☕ Java + Spring Boot
* 🐘 PostgreSQL
* 📡 Apache Kafka
* 🔄 Kafka Streams

### DevOps

* 🐳 Docker & Docker Compose
* 📦 Maven

---

# 📁 4. Complete Project Structure

```
EVENT-DRIVEN_CQRS/
│
├── command-service/
│   ├── src/
│   │   ├── main/java/com/example/command/
│   │   │   ├── config/KafkaConfig.java
│   │   │   ├── controller/
│   │   │   │   ├── OrderController.java
│   │   │   │   └── ProductController.java
│   │   │   ├── domain/
│   │   │   │   ├── Order.java
│   │   │   │   └── Product.java
│   │   │   ├── dto/
│   │   │   │   ├── ApiResponse.java
│   │   │   │   ├── OrderRequest.java
│   │   │   │   └── ProductRequest.java
│   │   │   ├── event/
│   │   │   │   ├── OrderCreatedEvent.java
│   │   │   │   ├── OrderUpdatedEvent.java
│   │   │   │   ├── ProductCreatedEvent.java
│   │   │   │   ├── ProductDeletedEvent.java
│   │   │   │   ├── ProductEvent.java
│   │   │   │   └── ProductUpdatedEvent.java
│   │   │   ├── repository/
│   │   │   │   ├── OrderRepository.java
│   │   │   │   └── ProductRepository.java
│   │   │   ├── service/
│   │   │   └── CommandServiceApplication.java
│   │   │
│   │   └── resources/application.yml
│   │
│   │   └── test/java/com/example/command/
│   │       ├── controller/
│   │       │   ├── OrderControllerTest.java
│   │       │   └── ProductControllerTest.java
│   │       └── service/
│   │           ├── OrderServiceTest.java
│   │           └── ProductServiceTest.java
│   │
│   ├── Dockerfile
│   └── pom.xml
│
├── query-service/
│   ├── src/
│   │   ├── main/java/com/example/query/
│   │   │   ├── controller/AnalyticsController.java
│   │   │   ├── model/
│   │   │   │   ├── OrderEvent.java
│   │   │   │   └── ProductEventWrapper.java
│   │   │   ├── streams/AnalyticsTopology.java
│   │   │   └── QueryServiceApplication.java
│   │   │
│   │   └── resources/application.yml
│   │
│   │   └── test/java/com/example/query/
│   │       └── streams/AnalyticsTopologyTest.java
│   │
│   ├── Dockerfile
│   └── pom.xml
│
├── seeds/init.sql
├── tests/
├── docker-compose.yml
├── .env.example
├── generate_project.py
└── README.md
```

---

# ⚙️ 5. Setup Instructions

### 🔹 Step 1: Start System

```bash
docker-compose up --build
```

---

### 🔹 Step 2: Verify Containers

```bash
docker ps
```

---

# 🧪 6. Testing Commands (PowerShell)

## ✅ Create Product

```powershell
$product = @{ name = "Gaming PC"; category = "Computers"; price = 2500.00 } | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8080/api/products" `
-Method POST `
-Body $product `
-ContentType "application/json"
```

---

## ✅ Create Order

```powershell
$orderItem = @{ productId = 1; quantity = 2; price = 2500.00 }

$order = @{
    customerId = 999
    items = @($orderItem)
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8080/api/orders" `
-Method POST `
-Body $order `
-ContentType "application/json"
```

---

## 📊 Product Sales

```powershell
Invoke-RestMethod `
-Uri "http://localhost:8081/api/analytics/products/1/sales"
```

---

## 📊 Category Revenue

```powershell
Invoke-RestMethod `
-Uri "http://localhost:8081/api/analytics/categories/Computers/revenue"
```

---

# 📡 7. Kafka Topics

| Topic          | Description    |
| -------------- | -------------- |
| product-events | Product events |
| order-events   | Order events   |

---

# 🔄 8. Event Flow

1. Product created → Kafka
2. Order created → Kafka
3. Query service consumes events
4. Kafka Streams processes data
5. Aggregates stored in state stores
6. APIs return analytics

---

# 📊 9. Analytics Features

* ✅ Product sales aggregation
* ✅ Category revenue calculation
* ✅ Real-time updates
* ✅ Stream-table join

---

# 🧠 10. Kafka Streams Processing

* KStream + KTable Join
* Aggregations:

  * product-sales-store
  * category-revenue-store
  * hourly-sales-store
* Exactly-once processing enabled

---

# 🐞 11. Debugging

## Check Kafka Messages

```bash
docker exec kafka kafka-console-consumer \
--bootstrap-server localhost:9092 \
--topic order-events \
--from-beginning
```

---

## Check Logs

```bash
docker logs command_service
docker logs query_service
```

---

# ⚠️ 12. Important Notes

* Kafka Streams is **stateful**
* Restart clears analytics

### Reset System

```bash
docker-compose down -v
docker-compose up --build
```

---

# 🔐 13. Environment Variables

```
DB_HOST=db
DB_PORT=5432
POSTGRES_DB=analytics_db
POSTGRES_USER=user
POSTGRES_PASSWORD=password

KAFKA_BOOTSTRAP_SERVERS=kafka:9092
KAFKA_STREAMS_APP_ID=ecommerce-analytics
```

---

# 🏆 14. Key Highlights

* 🚀 Scalable microservices
* ⚡ Real-time analytics
* 🔥 Event-driven architecture
* 📊 High-performance read model
* 🐳 Fully containerized

---

# 👩‍💻 Author

**Kovvuri Harshitha**
- Email: harshitahanisha@gmail.com
- Github Repo Url: "https://github.com/HarshithaKovvuri17/event-driven-ecommerce-analytics-system.git"

---

# ⭐ Final Summary

This project demonstrates:

- ✔ CQRS architecture
- ✔ Kafka-based event processing
- ✔ Real-time analytics system
- ✔ Production-ready backend design

---
