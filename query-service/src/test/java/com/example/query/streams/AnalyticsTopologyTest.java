package com.example.query.streams;

import com.example.query.model.OrderEvent;
import com.example.query.model.ProductEventWrapper;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.common.serialization.StringSerializer;
import org.apache.kafka.streams.StreamsBuilder;
import org.apache.kafka.streams.TestInputTopic;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.TopologyTestDriver;
import org.apache.kafka.streams.state.KeyValueStore;
import org.apache.kafka.streams.state.WindowStore;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.kafka.support.serializer.JsonSerializer;

import java.math.BigDecimal;
import java.util.List;
import java.util.Properties;

import static org.assertj.core.api.Assertions.assertThat;

class AnalyticsTopologyTest {

    private TopologyTestDriver testDriver;
    private TestInputTopic<String, ProductEventWrapper> productTopic;
    private TestInputTopic<String, OrderEvent> orderTopic;

    @BeforeEach
    void setup() {
        AnalyticsTopology analyticsTopology = new AnalyticsTopology();
        StreamsBuilder builder = new StreamsBuilder();
        analyticsTopology.kStreamTopology(builder);
        Topology topology = builder.build();

        Properties props = new Properties();
        props.put("application.id", "test");
        props.put("bootstrap.servers", "dummy:1234");
        props.put("default.key.serde", Serdes.String().getClass().getName());
        props.put("default.value.serde", Serdes.String().getClass().getName());

        testDriver = new TopologyTestDriver(topology, props);

        productTopic = testDriver.createInputTopic(
                "product-events",
                new StringSerializer(),
                new JsonSerializer<ProductEventWrapper>()
        );

        orderTopic = testDriver.createInputTopic(
                "order-events",
                new StringSerializer(),
                new JsonSerializer<OrderEvent>()
        );
    }

    @AfterEach
    void tearDown() {
        testDriver.close();
    }

    @Test
    void shouldAggregateProductSalesAndCategoryRevenue() {
        // 1. Create a product
        ProductEventWrapper product = new ProductEventWrapper();
        product.eventType = "ProductCreated";
        product.payload = new ProductEventWrapper.Payload();
        product.payload.id = 1;
        product.payload.name = "Laptop";
        product.payload.category = "Tech";
        product.payload.price = new BigDecimal("1000.0");

        productTopic.pipeInput("1", product);

        // 2. Create an order
        OrderEvent order = new OrderEvent();
        order.eventType = "OrderCreated";
        order.payload = new OrderEvent.Payload();
        order.payload.id = 101;
        order.payload.items = List.of(createOrderItem(1, 2, 1000.0));

        orderTopic.pipeInput("101", order);

        // 3. Verify Product Sales Store
        KeyValueStore<String, Double> productStore = testDriver.getKeyValueStore(AnalyticsTopology.PRODUCT_SALES_STORE);
        assertThat(productStore.get("1")).isEqualTo(2000.0);

        // 4. Verify Category Revenue Store
        KeyValueStore<String, Double> categoryStore = testDriver.getKeyValueStore(AnalyticsTopology.CATEGORY_REVENUE_STORE);
        assertThat(categoryStore.get("Tech")).isEqualTo(2000.0);
    }

    private OrderEvent.OrderItem createOrderItem(Integer productId, Integer quantity, Double price) {
        OrderEvent.OrderItem item = new OrderEvent.OrderItem();
        item.productId = productId;
        item.quantity = quantity;
        item.price = price;
        return item;
    }
}
