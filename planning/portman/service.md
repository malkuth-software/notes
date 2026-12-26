# Portman • Service boundary for the first build

SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception

The caller controls the compiler, including its ability to run a linker and load code. Run over private inherited pipes for one trusted caller with the same authority. Do not bind to a network interface or a shared socket. Use no credentials for a test. The conventional compiler works unchanged with no connection.

## Exchange

Use the little-endian 16-byte header of D04. The first word counts only the payload. The next two fields are unsigned 16-bit version (1) and kind. The last eight bytes are the unsigned request ID. Concatenate counted strings as a 32-bit length and that many raw bytes. Never transmit native structure memory. NUL is valid in compiler input and captured streams, invalid in words passed to a native process. Scope version 1 words to well-formed UTF-8 with no normalization. Accept successive jobs one at a time. Closing input while a request is active abandons it and ends the session.

| Kind | ID | Contents |
|---|---|---|
| 1 submit | Positive, greater than every earlier submission | 32-bit driver index, timeout in milliseconds, argument count and environment count. Counted absolute working directory, ordered arguments excluding argv[0], ordered NAME=value entries, counted stdin. The environment count 0xffffffff means inherit and carries no entries. Zero means explicitly empty. |
| 2 cancel | Active job | Empty. A late cancel cannot change a settled answer. |
| 3 stop | 0 | Empty. End the session, cancelling any current child. |
| 4 acknowledge | 0 | 64-bit sequence from the outstanding ping. |
| 5 statistics | 0 | Empty. Only accepted while idle. |
| 128 accepted | Job | Empty. The request has been validated and reserved. There will be at most one attempt. |
| 129 complete | Job | 32-bit tag, 32-bit code. For normal exit (0) or signal (1), append counted stdout then counted stderr. The code is the exit status or signal number. Refused (2), cancelled (3), timed out (4) and internal failure (5) carry only a stable reason code. A normal compiler error is an exit. |
| 130 ping | 0 | 64-bit sequence. While active, keep at most one ping outstanding. The client continues draining frames and answers it even during cancellation. |
| 131 counters | 0 | Six unsigned 64-bit cumulative counters. Submissions, launches, completions sent, cancellations, timeouts and refusals. |

Driver indices name 0 clang, 1 clang++, 2 clang-cl, 3 clang-cpp, 4 llc and 5 ld.lld, selected under the fixed tool directory. A startup path comes from a trusted caller. Reject a missing driver as a service failure. No request can select an executable path. Commands include ordinary driver calls, direct frontend or assembler calls and lower-level jobs with explicit intermediate files. Never insert flags in ordinary jobs. The initial exchanges support full-file products and captured streams. No separate call can borrow a pointer into the previous job.

Limit a submit payload to 16 MiB, arguments and environment to 16,384 entries each, an individual word to 1 MiB, each reply stream to 32 MiB and a job deadline to 1–3,600,000 ms. Native OS limits can reject a smaller invocation. Reject an invalid count, truncated field, unsupported encoding or unconsumed trailing byte before starting a child. Treat malformed framing and a second simultaneous submission as fatal protocol errors. Reject IDs on overflow. The client drains a terminal record before submitting again. An acknowledgement of a ping in flight when a job completed is harmless. A disconnect never requests a retry.

## Pieces in build order

1. Apply only the required child fork atop the pinned STXlib in its own tree. Verify the fork's tests, allocator backend, capabilities and runtime binding. Use one installed state. No process-wide override of the host runtime.
2. The protocol defines typed IDs, tags, bounds, an owning job and a bounded frame decoder and writer. Own raw request bytes before forming any views into them. Make width conversions and overlap rules explicit. Allocate outside repeated parsing. Keep the compiler streams binary.
3. Execution accepts one validated job, the fixed tools and a cancellable context. Invoke through Child::start with a new process group, explicit working directory and captured streams, no shell. Feed stdin concurrently with draining stdout and stderr. Check context through reaping, terminate the owned group before reaping on cancellation, and wait for the leader. Keep safe when a child reads no input, closes one output early or keeps an output open through a descendant. No thread outside this piece signals or reaps that process.
4. The session owns a protocol reader, bounded worker mailbox, cancellation and the sole reply path. While a child runs, it must receive cancellation and detect peer loss. A timeout remains independent of a stalled peer. Keep ping replies and aggregate counters out of compiler output. Mark terminal cause once under synchronization. No blocking external work under this lock. Tear down communication and children before the state owners.
5. An independent test client encodes and verifies the wire. Use the same driver, path, arguments and fixtures through both routes in an empty directory. Check failures and activity, including an unresponsive or disappearing consumer. Run the complete service tests with sanitizers as well as in release. Document live limits and any unsupported cases precisely.
