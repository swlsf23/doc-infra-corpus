package io.docinfra.corpus.items;

/**
 * Stable identifier for an {@link Item} row inside the dummy catalog.
 *
 * <p>Real systems might wrap UUID, ULID, or surrogate keys. Here it is a small typed wrapper so
 * JavaDoc and static analysis can talk about “item ids” instead of bare {@link String}.
 *
 * @param value opaque non-blank key assigned by the repository when an item is created
 */
public record ItemId(String value) {}
