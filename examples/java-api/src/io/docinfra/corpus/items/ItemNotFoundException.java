package io.docinfra.corpus.items;

/**
 * Raised when a caller addresses an {@link ItemId} that does not exist or is not visible under
 * the caller’s authorization scope (this dummy API does not model auth; treat as “missing”).
 */
public class ItemNotFoundException extends RuntimeException {

  /**
   * @param id the identifier that could not be resolved
   */
  public ItemNotFoundException(ItemId id) {
    super("No item for id=" + id.value());
  }
}
