package io.docinfra.corpus.items;

/**
 * High-level façade that bundles catalog operations with health and metrics for tutorial-style
 * JavaDoc (“this is the one class application code wires”).
 *
 * <p>This type is deliberately small: it forwards to {@link ItemsRepository} and {@link
 * HealthCheck} so narrative documentation can point beginners at a single entry type.
 */
public final class ItemsFacade {

  private final ItemsRepository items;
  private final HealthCheck health;
  private final ItemsMetrics metrics;

  /**
   * @param items backing repository; must not be {@code null}
   * @param health liveness probe; must not be {@code null}
   * @param metrics telemetry sink; must not be {@code null}
   */
  public ItemsFacade(ItemsRepository items, HealthCheck health, ItemsMetrics metrics) {
    this.items = items;
    this.health = health;
    this.metrics = metrics;
  }

  /**
   * @return repository port for advanced callers
   */
  public ItemsRepository items() {
    return items;
  }

  /**
   * @return last probe snapshot for wiring into readiness endpoints in real apps
   */
  public HealthSnapshot health() {
    return health.probe();
  }

  /**
   * Factory helper that wires the stock in-memory stack with no-op metrics.
   *
   * @return façade ready for demos
   */
  public static ItemsFacade createInMemoryDemo() {
    ItemsRepository repo = new InMemoryItemsRepository();
    HealthCheck hc = new DefaultSystemHealthCheck();
    ItemsMetrics m = new NoOpItemsMetrics();
    return new ItemsFacade(repo, hc, m);
  }
}
