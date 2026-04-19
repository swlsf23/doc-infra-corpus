package io.docinfra.corpus.items;

/**
 * Input DTO for {@link ItemsRepository#createItem(CreateItemRequest)}.
 *
 * @param name initial display name; callers should trim whitespace before invoking the repository
 * @param initialState first {@link ItemState}; most callers pass {@link ItemState#ACTIVE}
 */
public record CreateItemRequest(String name, ItemState initialState) {}
