package io.docinfra.corpus.items;

/**
 * Lifecycle bucket for catalogued items.
 *
 * <p>Enum constants are a natural place for one-line blurbs; many IDEs surface them during code
 * completion.
 */
public enum ItemState {
  /** Visible to default list APIs and considered live. */
  ACTIVE,

  /** Retained for audit but hidden from ordinary listings. */
  ARCHIVED,

  /** Treated as removed; reads should generally surface {@link ItemNotFoundException}. */
  DELETED
}
