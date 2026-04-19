package io.docinfra.corpus.items;

import java.time.Instant;

/**
 * Point-in-time health signal returned from {@link HealthCheck}.
 *
 * @param ok whether the dependency is considered healthy
 * @param detail short human sentence for dashboards
 * @param checkedAt when the probe ran (UTC)
 */
public record HealthSnapshot(boolean ok, String detail, Instant checkedAt) {}
