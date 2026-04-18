package com.example.query.controller;

import org.apache.kafka.streams.KafkaStreams;
import org.apache.kafka.streams.KeyValue;
import org.apache.kafka.streams.StoreQueryParameters;
import org.apache.kafka.streams.kstream.Windowed;
import org.apache.kafka.streams.state.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.kafka.config.StreamsBuilderFactoryBean;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.*;

@RestController
@RequestMapping("/api/analytics")
public class AnalyticsController {

    private final StreamsBuilderFactoryBean factoryBean;

    public AnalyticsController(StreamsBuilderFactoryBean factoryBean) {
        this.factoryBean = factoryBean;
    }

    private KafkaStreams getStreams() {
        return factoryBean.getKafkaStreams();
    }

    // 12. GET /api/analytics/products/{productId}/sales
    @GetMapping("/products/{productId}/sales")
    public Map<String, Object> getProductSales(@PathVariable String productId) {
        ReadOnlyKeyValueStore<String, Double> store = getStreams().store(
                StoreQueryParameters.fromNameAndType("product-sales-store", QueryableStoreTypes.keyValueStore())
        );

        Double sales = store.get(productId);
        Map<String, Object> response = new HashMap<>();
        response.put("productId", productId);
        response.put("totalSales", sales != null ? sales : 0.0);
        return response;
    }

    // 13. GET /api/analytics/categories/{categoryName}/revenue
    @GetMapping("/categories/{categoryName}/revenue")
    public Map<String, Object> getCategoryRevenue(@PathVariable String categoryName) {
        ReadOnlyKeyValueStore<String, Double> store = getStreams().store(
                StoreQueryParameters.fromNameAndType("category-revenue-store", QueryableStoreTypes.keyValueStore())
        );

        Double revenue = store.get(categoryName);
        Map<String, Object> response = new HashMap<>();
        response.put("category", categoryName);
        response.put("totalRevenue", revenue != null ? revenue : 0.0);
        return response;
    }

    // 14. GET /api/analytics/hourly-sales?start={iso_timestamp}&end={iso_timestamp}
    @GetMapping("/hourly-sales")
    public List<Map<String, Object>> getHourlySales(@RequestParam String start, @RequestParam String end) {
        ReadOnlyWindowStore<String, Double> store = getStreams().store(
                StoreQueryParameters.fromNameAndType("hourly-sales-store", QueryableStoreTypes.windowStore())
        );

        Instant startTime = Instant.parse(start);
        Instant endTime = Instant.parse(end);

        List<Map<String, Object>> result = new ArrayList<>();
        KeyValueIterator<Windowed<String>, Double> iterator = store.all();

        while (iterator.hasNext()) {
            KeyValue<Windowed<String>, Double> entry = iterator.next();
            Instant windowStart = entry.key.window().startTime();
            Instant windowEnd = entry.key.window().endTime();

            if ((windowStart.equals(startTime) || windowStart.isAfter(startTime)) && 
                (windowEnd.equals(endTime) || windowEnd.isBefore(endTime))) {
                
                Map<String, Object> windowData = new HashMap<>();
                windowData.put("windowStart", windowStart.toString());
                windowData.put("windowEnd", windowEnd.toString());
                windowData.put("totalSales", entry.value);
                result.add(windowData);
            }
        }
        iterator.close();
        
        // Sort by windowStart
        result.sort(Comparator.comparing(m -> (String) m.get("windowStart")));
        
        return result;
    }

    // 15. GET /api/analytics/topology
    @GetMapping("/topology")
    public String getTopology() {
        return factoryBean.getTopology().describe().toString();
    }
}