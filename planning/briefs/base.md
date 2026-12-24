# Brief: MIR.Base

Program 4 of MIR (`planning/MIR.md`, section 4.4). Parents: MIR.Core, MIR.Order. Tree: `mir/base/` in malkuth-software/stx_build. Integrator branch: `mir/base`. Starts when MIR.Order builds in the yard.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

The owner requires of MIR "a persistent computational database system with dependency tracking and incremental invalidation", and that "the online system should permit changes without discarding all previously established work", preserving rollback "only to the extent that caches can maintain a stale history and efficiently retrieve and bring back into warm depth items that are once again useful". Construct that database. Every program of MIR that computes anything worth keeping registers a kind of question here and a producer for it; this program stores each answer with the exact observations that produced it, decides when a stored answer still holds, runs the producer when it does not, and never runs a producer whose observations are unchanged. It knows nothing of compilers: a question's subject and an answer's payload are opaque bytes to it.

The owner has ruled that validating retained products against fresh ones is ceremony, and that "the use of common hash metadata and touched records as part of a file format is sufficient". The whole trust model is therefore: a stored object is what its content identity says it is, and a touched mark orders retention. Verify an identity when bytes arrive from outside the store; verify nothing else, ever.

The properties to preserve: an answer returned for a question in a view of the world equals what its producer would compute from scratch in that view; the bytes of every stored object, and the identity of every index, depend only on content and never on the order of insertion, the worker count, the process, the host or the time; after any crash the store opens at a state that was once committed. The objectives, in order: the time to establish that nothing changed; the time to find one stored answer; the bytes written per new answer.

Write in the MIR dialect and under the conventions of section 2 of `briefs/core.md`. Reach all storage through one small interface, `Storage`, with two implementations: the real one over MIR.Core `os`, and a simulated one in memory that can drop unsynchronized writes at any chosen point, on which the crash tests run.

## 2. Storage

### 2.1 `segment`

All stored bytes are frames in segment files. A frame is a header (kind byte, payload length, the payload's 16-byte content identity) and the payload. A segment is append-only while open, capped at 64 MiB, and immutable once sealed; a sealed segment ends in a sorted index of its frames and then a trailer holding the 32-byte digest of every byte before the trailer, and the file is named by that digest. The trailer is the whole of what the owner calls self-signing here: it lets a file that has travelled over a network show that nothing is missing, by matching its own contents. It proves nothing else. No key, certificate or signature exists anywhere in MIR; the owner's ruling is "we are not worried about securing in motion. we're only worried about unique fingerprints". Every file of the store that is meant to travel (a sealed segment, a layer's root file) ends in such a trailer; nothing that stays local needs one. An object is addressed by its identity alone; where it lies is local knowledge. Reading maps the segment and returns a span, never a copy.

### 2.2 `locate`

The location directory maps an identity to segment, offset and length, and holds beside each entry the local, non-canonical facts: the generation at which the object was last touched and the cost its producer reported. It is a memory-mapped open-addressing file private to one store, updated in place by the lease holder, and entirely rebuildable by scanning sealed segments' indexes; a missing or stale entry can only cause a miss, never a wrong answer, so it needs no atomic commit, only a watermark of which segments it covers.

### 2.3 `trie`

Every persistent map in MIR is a canonical prefix trie over 16-byte keys with a value size fixed per map. A page is at most 16 KiB and is itself a stored object, named by its content. A leaf holds entries sorted by key; an interior page holds a 256-bit occupancy map and the identities of its children for the next eight bits of the key. A node is a leaf exactly when the entries under its prefix fit one page, so that the set of entries alone determines every page and therefore the root's identity: two stores that hold the same entries hold the same pages. Updates copy the pages on the path and share the rest. Provide lookup, insertion, removal with merging back to a leaf, iteration in key order, application of a sorted batch of updates in one pass that writes each affected page once, and the difference of two roots by descending only where page identities differ.

### 2.4 `root` and `share`

A generation is one root record: a number, the roots of the store's named tries, and its own digest. Committing writes the new pages, seals what is full, synchronizes, writes the root record to a temporary name, synchronizes it, renames it over the current one, and synchronizes the directory. Opening reads the current root; if it fails its digest the previous one, kept beside it, is taken.

Several `mir` processes use one store at once. Each process owns a presence file it holds locked for as long as it lives, recording the generation it reads from, and appends only to its own staging segments. One process at a time holds the lease, an exclusive lock on a lease file, and only the lease holder seals staging segments into the store, updates the location directory and commits a root. A process stages every new answer as it is produced and takes the lease to merge a whole batch: at the end of a build, or when its staged batch reaches a stated bound. It never commits per answer. Merging applies the process's batch of trie updates to the current root, whatever generation that now is. Two processes that staged the same question hold, by determinism, equal answers, and the first merged stands; unequal ones are the violation of section 4.2 and both are kept as the report. Staging segments whose presence lock is no longer held belong to a dead process: their complete frames are adopted, the rest discarded.

### 2.5 `history`

Roots are retained under a byte budget; an object is live while a retained root or an attached layer reaches it. Superseded answers therefore stay addressable until the budget forces a choice, and asking for an earlier state is asking while its answers are held; this is the whole of rollback. When the budget is exceeded, remove from the current root the answers with the least reported cost per byte, least recently touched first among equals, leave a tombstone where the selector structure of MIR.Cache requires one, and compact segments whose live fraction has fallen below a threshold by copying their live frames forward. Reading an answer touches it.

## 3. The world

### 3.1 `feature`

The registry of feature slots: permanent numbers with typed values (enumeration, integer, text, or the identity of a compound record), registered by the programs that read them, never reused. The first slots are the language and dialect, target architecture, target system, binary conventions, relocation model, arithmetic contract, optimization tier, instrumentation, debug policy and deployment floor; later numbers are registered project features. A feature set is a complete assignment, stored as an object, with an identity; a producer reads one slot at a time, and each read is an observation.

### 3.2 `root_names` and `view`

A named root is a name bound, per invocation, to a local directory: the source roots, the build output root, each toolchain and sysroot root. Inside the store a path exists only as a root's name and a relative path; a tool exists only as the identity of its bytes. A path outside every root makes the question that observed it unstorable, and says so.

A view is the world one build sees. The file-state table, local and non-canonical, maps a root-relative path to its size, times, file identity and content identity; the times and size only decide whether the content must be hashed again, and the content identity is the truth. When a file's content is first seen its bytes are copied into the store, and every later read of that content maps the store's immutable copy, so a file changed or truncated during a build can neither corrupt a reader nor fault it. A directory is read once per view into a listing object of names in byte order; a name probe is a byte-exact search of that listing, valid for as long as the listing's identity is unchanged; a listing that holds another name differing from the probed one only by letter case yields a refusal, since the answer would differ between hosts. Within one session the first observation of a path fixes it: a later differing read is a `busy` result naming the path. A probe inside the build output root is not answered from the disk at all but by the output resolver, an interface MIR.Build implements, which turns it into a demand on the action that produces the file.

Establishing a view for a build that has run before is one sweep: obtain the facts of every path the previous build observed, in parallel on the worker group, rehash those whose metadata changed, and form the view's identity as the root of the trie from path to content identity. An unchanged tree yields an unchanged identity, and the build's root question is then answered from the session memo or the store by one lookup.

## 4. Questions

### 4.1 `question`

A kind is registered with a number, a name, the module that produces it, a schema version, its producer function, and its projections. A persistent question is a kind, the kind's epoch and a subject of opaque bytes; its identity is the content identity of those. An answer is a stored object holding the payload's identity, the identity of each registered projection of the payload (a projection is a named part of the answer that others may depend on without depending on the rest, computed by a function the kind registers when the answer is produced), the producer's diagnostics as an object, and the cost. An observation is a typed read: the content of a path; a name probe across an ordered list of directories, recording each listing consulted; one feature slot; one environment value; one projection of another question's answer. A trace is the ordered list of the distinct observations one evaluation made, each with the identity of the value seen. Several questions asked together form one step, recorded in ascending order of question identity, whose answers are delivered together.

The epoch of a kind is the content identity of the digest of its producing module, taken from the file the stage build writes (`seedbuild epochs`), together with the schema version. It moves exactly when that module's code or the modules it inherits change. A kind may register a converter from an earlier schema version of its own answers.

### 4.2 `evaluate`

`ask(question)` and `ask_all(questions)` are called from within a task and return answers. An evaluation proceeds: return at once, without parking, if the session memo holds the question verified in this view. Otherwise join an evaluation of the same question already in flight. Otherwise ask the resolver for a stored trace of this question and replay it step by step in this view: each observation is evaluated afresh (a projection of another answer by asking that question first, which validates or recomputes it, and then comparing the projection's identity), and replay stops at the first difference. A trace that replays to its end yields its stored answer with no producer run. On a difference, or with no trace, submit the producer to MIR.Order as a task with a recorder; when it returns, store the answer and the trace through the resolver, record both in the session memo as verified in this view, and signal. Each evaluation is a task of its own so that the questions of one step proceed in parallel; a parent that recomputes a child and finds the projection it read unchanged is itself not recomputed.

The resolver is an interface. This program supplies the simple one, which keeps for each question its most recent trace; MIR.Cache supplies the one that keeps many paths and consults layers. Before any task parks on an evaluation, walk the waits-for relation among evaluations in flight from the awaited one; if it reaches the asker, return to the asker a cycle result listing the questions on the cycle, which the asking kind's own rules then judge. Priority of an evaluation's task is the remaining critical path: the stored cost of the question plus the greatest priority among those waiting on it.

Two evaluations of one question that agree on every observation up to some step must make the same next step. When a producer's trace diverges from a stored trace at a step whose preceding observations all match, keep both traces as a report, mark the kind at that epoch unreusable until its epoch changes, and continue with the fresh answer.

A session question (plan, rule 10) is not this program's question at all but an ordinary function call in some other program. Provide what it needs: access, from the running task, to the current evaluation's recorder; and `SessionMemo`, a table from a kind and key to a value and the list of primitive observations made while computing that value, so that a later evaluation in the same session that reuses the entry appends to its own trace those observations it has not already recorded.

### 4.3 `order`

The work-order record: operation (`resolve`, `plan`, `build`, `check`, `load`, `distill`), subject, feature set, the producers permitted, the tier requested and a cost bound. An order whose operation is `load` never starts a producer: a missing answer is its result. Tiers are costed: tier 0 is the least-cost correct product, and an answer at a higher tier satisfies an order for a lower one where the kind says so.

## 5. Tests and the done-when

Model-check the commit and lease protocols on the simulated storage: for bounded workloads of two and three processes, explore every interleaving of their storage operations and every crash point, and require that every reopening yields a committed generation, that no committed answer is lost, and that no partial state is ever visible. Generate workloads for evaluation: random acyclic dependency graphs of synthetic kinds whose producers compute a digest of what they observe, with projections that hide part of the answer; apply random edits to the synthetic files and features; after each edit require that every answer equals a from-scratch evaluation in a fresh store, that the set of producers run equals exactly the set whose observed values changed, and that the result is identical at 1, 2, 4 and 8 workers and under a thousand shuffle seeds of MIR.Order. Cover each class of fault: cycles; a producer that is deliberately nondeterministic; a file changed during a build; a probe that becomes positive; a probe ambiguous by case; an epoch change with and without a converter; eviction followed by a request for the evicted answer; a trie built by two different insertion orders having one root identity; kill at random points on real files.

Provide the tool `mir-base`: print a store's roots and statistics, verify every frame's identity, list why an answer was recomputed (the first differing observation), compact, and rebuild the location directory.

Base is done when, in the yard, built by the seed for x86-64 Linux natively and AArch64 Linux under emulation, every test above passes with and without sanitizers, two clean builds give identical bytes, and these are measured and reported on the build host: establishing an unchanged view of 10,000 files; one warm lookup through the session memo and one through the store; committing 100,000 new small answers.

## 6. Order of work

Four lines. First: `Storage` with its two implementations, then `segment` and `locate`. Second: `trie`, against the `Storage` header. Third: `feature`, `root_names`, `view`. Fourth: `question`, then `evaluate`, against the trie's and Order's headers. `root`, `share` and `history` follow on the first line, and `order` on the fourth. The model checker and the workload generators are pieces of their own and begin at once. Give each coder one module at a time with its section of this brief, section 2 of `briefs/core.md` and the owner's direction above.

MIR.Cache and MIR.Front's second part start as soon as you build, and every compiler program registers kinds with you; publish `question.hpp` and `evaluate.hpp` to `main` as early as they are stable. The integrator alone builds, in the yard on the NUC through the slot queue (`mir/boot/YARD.md`). Nothing is compiled on the laptop. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of the done-when; a tie over whether something belongs in Base or in another program.
