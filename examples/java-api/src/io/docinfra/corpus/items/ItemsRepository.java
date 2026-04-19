package io.docinfra.corpus.items;

import java.util.Optional;

/**
 * Persistence port for items. Implementations may be in-memory, JDBC, gRPC-backed, etc.
 *
 * <p>All mutating methods document failure modes via {@code @throws} so generated JavaDoc lists
 * them explicitly.
 */
public interface ItemsRepository {

  /**
   * Loads a single item by id.
   *
   * @param id which row to load
   * @return the item when found
   * @throws ItemNotFoundException when no visible row exists for {@code id}
   */
  Item get(ItemId id);

  /**
   * Lists items matching {@code filter}, continuing from {@code pageToken}.
   *
   * @param filter narrowing criteria; never {@code null}
   * @param pageToken cursor from a prior page, or {@link PageToken#first()}
   * @return page of results; may be empty
   */
  ItemPage list(ListItemsFilter filter, PageToken pageToken);

  /**
   * Inserts a new item row.
   *
   * @param request initial field values
   * @return fully populated {@link Item} including server-assigned id and revision
   * @throws ValidationException when {@code request} violates invariants
   * @throws DuplicateItemException when a uniqueness rule would be broken
   */
  Item createItem(CreateItemRequest request);

  /**
   * Applies a partial update when the revision matches.
   *
   * @param id which row to change
   * @param patch fields to merge
   * @return updated snapshot
   * @throws ItemNotFoundException when {@code id} is unknown
   * @throws ValidationException when patch contents are illegal
   */
  Item patchItem(ItemId id, PatchItemRequest patch);

  /**
   * Deletes an item permanently from the active catalog view.
   *
   * @param id which row to remove
   * @throws ItemNotFoundException when {@code id} is unknown
   */
  void deleteItem(ItemId id);

  /**
   * Optional lookup that does not throw when missing.
   *
   * @param id candidate id
   * @return present item or empty
   */
  Optional<Item> find(ItemId id);
}
