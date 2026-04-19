package io.docinfra.corpus.items;

import java.util.Optional;

/**
 * Partial update for an existing item. Empty optionals mean “leave that field unchanged”.
 *
 * @param name new title when present
 * @param state new lifecycle state when present
 * @param expectedRevision revision observed on the last read; repository rejects stale values
 */
public record PatchItemRequest(
    Optional<String> name, Optional<ItemState> state, ItemRevision expectedRevision) {}
