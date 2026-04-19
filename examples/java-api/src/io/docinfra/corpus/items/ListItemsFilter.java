package io.docinfra.corpus.items;

import java.util.Optional;

/**
 * Narrowing criteria for paged listing APIs on {@link ItemsRepository}.
 *
 * @param state when present, restricts results to that {@link ItemState}
 * @param namePrefix when present, matches names case-insensitively by prefix
 * @param pageSize soft maximum rows for one page; implementations may clamp to a ceiling
 */
public record ListItemsFilter(Optional<ItemState> state, Optional<String> namePrefix, int pageSize) {}
