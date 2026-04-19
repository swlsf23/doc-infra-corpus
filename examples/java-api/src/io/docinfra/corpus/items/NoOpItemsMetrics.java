package io.docinfra.corpus.items;

/**
 * {@link ItemsMetrics} implementation that discards all signals—handy when documentation samples
 * should not depend on a metrics backend.
 */
public final class NoOpItemsMetrics implements ItemsMetrics {

  /** Constructs a metrics sink that performs no work. */
  public NoOpItemsMetrics() {}

  @Override
  public void incrementCreates() {}

  @Override
  public void incrementDeletes() {}

  @Override
  public void recordListLatencyMs(long millis) {}
}
