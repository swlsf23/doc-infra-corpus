package io.docinfra.corpus.items;

/**
 * Optimistic-lock token carried on each {@link Item} snapshot.
 *
 * <p>Writers compare the caller-supplied revision with the latest stored revision; mismatches
 * signal concurrent modification. The in-memory sample may simplify conflict rules, but the
 * Javadoc still documents the intended contract.
 *
 * @param token opaque string minted by the repository on each successful mutation
 */
public record ItemRevision(String token) {}
