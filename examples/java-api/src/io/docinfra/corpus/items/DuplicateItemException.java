package io.docinfra.corpus.items;

/**
 * Raised when a uniqueness constraint would be violated—e.g. creating an item whose synthetic key
 * collides in this toy implementation. Documented for completeness even if the sample rarely
 * throws it.
 */
public class DuplicateItemException extends RuntimeException {

  /** @param message human-readable explanation for logs */
  public DuplicateItemException(String message) {
    super(message);
  }
}
