// No read is asked on a clock: the server's feed says what moved (`read-cache.ts`). These are the
// clocks left: a failed read's retry, a host's box, which no stream reaches, and the browser's own timings.

// A failed read that passes re-asks on it, a refused feed reopens on it, and the session probe
// retries on it.
export const RECONNECT_POLL_MS = 5000;

// A host's box asks its mounted reads on it, while it is on the reader's screen (`api/host-door.ts`).
export const HOST_BEAT_MS = 10_000;

export const GONE_NOTICE_MS = 8000;
export const COPY_FAILURE_NOTICE_MS = 5000;
export const COPIED_FLASH_MS = 1600;
