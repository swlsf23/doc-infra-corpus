package io.docinfra.corpus.items;

import java.util.List;
import java.util.Optional;

/**
 * One page of {@link Item} rows plus an optional continuation cursor.
 *
 * @param items ordered slice for this page; may be empty even when further pages exist
 * @param nextPage absent when the listing is exhausted
 */
public record ItemPage(List<Item> items, Optional<PageToken> nextPage) {}
