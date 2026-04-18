package com.example.query.streams;

import com.example.query.model.OrderEvent;
import com.example.query.model.ProductEventWrapper;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.common.utils.Bytes;
import org.apache.kafka.streams.StreamsBuilder;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.kstream.*;
import org.apache.kafka.streams.state.KeyValueStore;
import org.apache.kafka.streams.state.WindowStore;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.support.serializer.JsonSerde;

import java.time.Duration;
import java.util.Collections;

@Configuration
public class AnalyticsTopology {

    public static final String PRODUCT_SALES_STORE = "product-sales-store";
    public static final String CATEGORY_REVENUE_STORE = "category-revenue-store";
    public static final String HOURLY_SALES_STORE = "hourly-sales-store";

    @Bean
    public Topology kStreamTopology(StreamsBuilder builder) {

        // Serdes
        JsonSerde<ProductEventWrapper> productSerde = new JsonSerde<>(ProductEventWrapper.class);
        productSerde.ignoreTypeHeaders();

        JsonSerde<OrderEvent> orderSerde = new JsonSerde<>(OrderEvent.class);
        orderSerde.ignoreTypeHeaders();

        JsonSerde<OrderEvent.OrderItem> orderItemSerde = new JsonSerde<>(OrderEvent.OrderItem.class);
        orderItemSerde.ignoreTypeHeaders();

        // 1️⃣ Product Table (KTable) - Keyed by Product ID (String)
        KTable<String, ProductEventWrapper> productTable =
                builder.table(
                        "product-events",
                        Consumed.with(Serdes.String(), productSerde)
                );

        // 2️⃣ Orders Stream
        KStream<String, OrderEvent> ordersStream =
                builder.stream(
                        "order-events",
                        Consumed.with(Serdes.String(), orderSerde)
                )
                .filter((k, v) ->
                        v != null &&
                        "OrderCreated".equals(v.eventType) &&
                        v.payload != null
                );

        // 3️⃣ Extract Order Items (Enrich with category)
        KStream<String, OrderEvent.OrderItem> enrichedItems =
                ordersStream.flatMapValues(v -> v.payload.items != null ? v.payload.items : Collections.emptyList())
                .selectKey((k, v) -> String.valueOf(v.productId))
                .join(
                        productTable,
                        (orderItem, productWrapper) -> {
                            if (productWrapper != null && productWrapper.payload != null) {
                                orderItem.category = productWrapper.payload.getCategory();
                            }
                            return orderItem;
                        },
                        Joined.with(Serdes.String(), orderItemSerde, productSerde)
                );

        // 4️⃣ PRODUCT SALES AGGREGATION
        enrichedItems
                .groupByKey(Grouped.with(Serdes.String(), orderItemSerde))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + (value.quantity * value.price),
                        Materialized.<String, Double, KeyValueStore<Bytes, byte[]>>as(PRODUCT_SALES_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );

        // 5️⃣ CATEGORY REVENUE AGGREGATION
        enrichedItems
                .filter((k, v) -> v.category != null)
                .selectKey((k, v) -> v.category)
                .groupByKey(Grouped.with(Serdes.String(), orderItemSerde))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + (value.quantity * value.price),
                        Materialized.<String, Double, KeyValueStore<Bytes, byte[]>>as(CATEGORY_REVENUE_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );

        // 6️⃣ HOURLY SALES AGGREGATION (Tumbling window with 10m grace period)
        ordersStream
                .mapValues(v -> v.payload.items.stream()
                        .mapToDouble(i -> i.quantity * i.price)
                        .sum()
                )
                .groupByKey(Grouped.with(Serdes.String(), Serdes.Double()))
                .windowedBy(TimeWindows.ofSizeAndGrace(Duration.ofHours(1), Duration.ofMinutes(10)))
                .aggregate(
                        () -> 0.0,
                        (key, value, aggregate) -> aggregate + value,
                        Materialized.<String, Double, WindowStore<Bytes, byte[]>>as(HOURLY_SALES_STORE)
                                .withKeySerde(Serdes.String())
                                .withValueSerde(Serdes.Double())
                );

        return builder.build();
    }
}