package io.docinfra.corpus.items;

/**
 * Optional metrics surface for observability hooks. Implementations might delegate to Micrometer,
 * Dropwizard metrics, or no-op in tests.
 */
public interface ItemsMetrics {

  /** Increment counter for successful creates. */
  void incrementCreates();

  /** Increment counter for successful deletes. */
  void incrementDeletes();

  /** Record latency of a list operation in milliseconds (dummy API may no-op). */
  void recordListLatencyMs(long millis);
}
