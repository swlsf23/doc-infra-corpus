package io.docinfra.corpus.items;

import java.time.Instant;

/**
 * Immutable snapshot of a catalog item returned from read APIs.
 *
 * @param id stable identifier; never {@code null} for instances produced by this package
 * @param name human-facing label; repositories may enforce length and charset rules
 * @param state coarse lifecycle classification
 * @param revision optimistic-lock token clients must echo on conditional updates
 * @param createdAt instant the row first appeared (UTC)
 * @param updatedAt instant of last successful mutation (UTC)
 */
public record Item(
    ItemId id,
    String name,
    ItemState state,
    ItemRevision revision,
    Instant createdAt,
    Instant updatedAt) {}
