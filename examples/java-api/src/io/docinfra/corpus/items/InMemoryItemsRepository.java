package io.docinfra.corpus.items;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Minimal in-memory {@link ItemsRepository} for corpus demos. Not thread-safe beyond {@link
 * ConcurrentHashMap} guarantees; behavior favors readability over edge-case perfection.
 */
public final class InMemoryItemsRepository implements ItemsRepository {

  private final Map<String, Item> rows = new ConcurrentHashMap<>();
  private final AtomicLong rev = new AtomicLong(1);

  /** Constructs an empty catalog. */
  public InMemoryItemsRepository() {}

  /**
   * @param id primary key to resolve
   * @return live item row
   * @throws ItemNotFoundException when missing
   */
  @Override
  public Item get(ItemId id) {
    return find(id).orElseThrow(() -> new ItemNotFoundException(id));
  }

  /**
   * @param filter optional narrowing; must not be {@code null}
   * @param pageToken continuation token from a prior call
   * @return slice plus optional next cursor
   */
  @Override
  public ItemPage list(ListItemsFilter filter, PageToken pageToken) {
    List<Item> all = new ArrayList<>(rows.values());
    List<Item> out = new ArrayList<>();
    for (Item it : all) {
      if (filter.state().isPresent() && it.state() != filter.state().get()) {
        continue;
      }
      if (filter.namePrefix().isPresent()) {
        String p = filter.namePrefix().get().toLowerCase();
        if (!it.name().toLowerCase().startsWith(p)) {
          continue;
        }
      }
      out.add(it);
    }
    int limit = Math.max(1, Math.min(100, filter.pageSize()));
    int start = pageToken.cursor().isEmpty() ? 0 : Math.min(out.size(), pageToken.cursor().hashCode() % (out.size() + 1));
    int end = Math.min(out.size(), start + limit);
    List<Item> slice = out.subList(start, end);
    Optional<PageToken> next = end < out.size() ? Optional.of(new PageToken("p" + end)) : Optional.empty();
    return new ItemPage(List.copyOf(slice), next);
  }

  /**
   * @param request initial fields
   * @return persisted row
   * @throws ValidationException on blank name
   */
  @Override
  public Item createItem(CreateItemRequest request) {
    if (request.name() == null || request.name().isBlank()) {
      throw new ValidationException("blank_name", "name must be non-blank");
    }
    String id = UUID.randomUUID().toString();
    Instant now = Instant.now();
    Item item =
        new Item(
            new ItemId(id),
            request.name().trim(),
            request.initialState(),
            new ItemRevision("r" + rev.getAndIncrement()),
            now,
            now);
    rows.put(id, item);
    return item;
  }

  /**
   * @param id row key
   * @param patch merge instructions
   * @return updated row
   * @throws ItemNotFoundException when missing
   * @throws ValidationException on revision mismatch
   */
  @Override
  public Item patchItem(ItemId id, PatchItemRequest patch) {
    Item cur = get(id);
    if (!cur.revision().token().equals(patch.expectedRevision().token())) {
      throw new ValidationException("stale_revision", "revision mismatch");
    }
    String name = patch.name().orElse(cur.name());
    ItemState st = patch.state().orElse(cur.state());
    Instant now = Instant.now();
    Item next =
        new Item(
            cur.id(),
            name,
            st,
            new ItemRevision("r" + rev.getAndIncrement()),
            cur.createdAt(),
            now);
    rows.put(id.value(), next);
    return next;
  }

  /**
   * @param id row key
   * @throws ItemNotFoundException when missing
   */
  @Override
  public void deleteItem(ItemId id) {
    if (rows.remove(id.value()) == null) {
      throw new ItemNotFoundException(id);
    }
  }

  /**
   * @param id candidate key
   * @return row when present
   */
  @Override
  public Optional<Item> find(ItemId id) {
    return Optional.ofNullable(rows.get(id.value()));
  }
}
