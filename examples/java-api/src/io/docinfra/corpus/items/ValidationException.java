package io.docinfra.corpus.items;

/**
 * Raised when caller-supplied fields fail validation rules (blank name, illegal state transition,
 * etc.). Carries a stable {@code code} string for machine-readable error reporting.
 */
public class ValidationException extends RuntimeException {

  private final String code;

  /**
   * @param code short machine key such as {@code blank_name}
   * @param message longer explanation suitable for operators
   */
  public ValidationException(String code, String message) {
    super(message);
    this.code = code;
  }

  /** @return machine-oriented error key */
  public String code() {
    return code;
  }
}
