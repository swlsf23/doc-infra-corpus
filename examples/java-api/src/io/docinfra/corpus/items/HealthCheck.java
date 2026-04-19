package io.docinfra.corpus.items;

/**
 * Pluggable probe used by {@link ItemsFacade} to answer “is this component alive?”.
 *
 * <p>Real stacks might ping databases, queues, or feature flags. The dummy implementation always
 * reports success but still documents the shape.
 */
public interface HealthCheck {

  /**
   * @return current liveness snapshot; never {@code null}
   */
  HealthSnapshot probe();
}
