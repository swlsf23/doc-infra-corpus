package io.docinfra.corpus.items;

/**
 * Opaque cursor for forward-only pagination through {@link ItemPage}.
 *
 * <p>Callers must not parse or construct arbitrary values—only tokens returned from prior pages
 * are valid, except {@link #first()} which denotes the initial page.
 *
 * @param cursor serialized bookmark into the result stream; empty string means “first page”
 */
public record PageToken(String cursor) {

  /**
   * @return token representing the first page of any listing
   */
  public static PageToken first() {
    return new PageToken("");
  }
}
