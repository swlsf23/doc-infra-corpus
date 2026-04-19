package io.docinfra.corpus.items;

import java.time.Instant;

/**
 * Trivial {@link HealthCheck} that always reports {@code ok=true}. Useful as a stand-in when
 * wiring examples without external dependencies.
 */
public final class DefaultSystemHealthCheck implements HealthCheck {

  /** Builds a probe with a fixed friendly detail string. */
  public DefaultSystemHealthCheck() {}

  @Override
  public HealthSnapshot probe() {
    return new HealthSnapshot(true, "Synthetic corpus: no external checks configured.", Instant.now());
  }
}
