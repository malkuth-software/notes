# MIR: the flow

2026-12-24. This replaces the order and framing of `MIR.md` and every brief that presumes a compiler at the centre. It is the owner's flow, stated on 2026-12-24, with the open points worked out. Nothing here is built.

## The owner's statement

> we start with a work order. its a specification. build this package. it exists as a definition- a configuration, against a branch, with or without a revision. thats simple. it may link other files, each of which also involves lists of files, and a specific revision or latest. the files in turn obviously need to be compiled. this is an online system.
>
> parsing and turning this into orders happens in mere milliseconds. a file at a revision is itself a record. we can easily check 10k hashed records against an online set of hashes. those hashes are agnostic(meaning they could correspond to any valid piece of the process) and revokable. the question is really how they get updated and revoked.
>
> dependency is easy. it doesnt exist until the build is done. it is itself merely a revocation graph. an online system could move forward on a branch. the system also needs a way to say- based on some other branch you may already have cache'd.
>
> revocations are not retroactive- they're overlays.
>
> the work order didnt bring me xyz @ cache'd . they brought me @ now. so i need to know if now contains then. I need to know that very quickly, for every file i have a version of. I dont need to know it when I get a build request. I need to know it when my repository i am tracking receives an update.
>
> ideally, i'm already compiling. i dont even need the request- im preparing the cache in advance.
>
> we need to intelligently bifurcate what is retained, what is instantated, and what is live. the total mir cache pipeline is live. only the parts that describe results that can be reused are cache'd offline.
>
> the first pass is not the final one, there's then a pass that looks for stuff which hasnt been retrieved yet and looks for earlier outputs in the chain that are valid to expand. in the end, only the minimal work is done.

## 1. Records

Everything is a record named by the hash of its content: a source file at a revision (Git's own hash of the file), and the output of any step. A hash says nothing of which step made it. The online set is the hashes good at a version.

A step's output is filed under a key made from the step, the hashes of the inputs it read, and the paths it looked for and did not find. A wrong key can only miss. It cannot return the wrong record.

## 2. Work orders

A work order is a definition: a package, a configuration, a branch, a revision or latest. It names other packages the same way. Resolving one is reading definitions and pinning each "latest" to a head, in milliseconds. The definition's format is `MANIFEST.md`.

## 3. Tracking

The system tracks each repository it has an order for. One call to the remote gives a branch's head hash. It is made on a timer or on a push notice, never because a build was asked.

When a head moves, Git compares the old tree with the new and returns the paths whose hashes differ, skipping unchanged directories whole. A hundred commits forward is one comparison of two trees.

## 4. Dependency is the revocation graph

Nothing is declared ahead. When a step finishes it leaves what it read. That list, turned round, says: if this input changes, this output is revoked.

On an update the changed paths are followed through the graph to the outputs that read them. The result is an overlay for the new version: the hashes revoked there. Nothing is deleted. Outputs stay good for the versions they were good for.

"Now contains then" for an output: every input it read has the same hash in the new tree, and every path it found absent is still absent. It is a membership test, made for everything held, when the update arrives.

Another branch needs nothing special: the same file hash is the same record. A new branch is compared with the nearest version already tracked.

The graph only predicts. Correctness rests on the keys of section 1.

## 5. Already compiling

An update starts the revoked steps at once, for the configurations of section 8's first question. Each component yields its output to the online set as it finishes. A request then finds the work done or in flight.

## 6. Live, instantiated, retained

- Live: every step's output, on the build server.
- Instantiated: what one machine has pulled or made for the orders it serves.
- Retained: the frozen, offline cache. It holds only what is reusable elsewhere: the prepared object from the middle of the chain that depends on no platform, and the finished piece for each platform and system.

Each platform and system is an independent set. Nothing is asked by platform at the level of a file; a machine takes the set for its platform.

Whether a middle object is free of the platform is not ruled per file. It is read off what the step read: a list holding no platform setting makes the object common to all, and one that holds one makes it that platform's.

## 7. Resolving an order

1. Take every finished piece whose hash is good. Those files are done.
2. For what is missing, take the middle object that is good and run only the rest of the chain.
3. Build what remains from source.

Only the least work is done.

## 8. What is next

In the order they depend on each other:

1. The record set and its overlays: how hashes, keys, read lists and per-version overlays are stored so that the membership test over ten thousand records and a fetch by a cold machine are both fast.
2. The tracker: repositories, heads, the tree comparison, and the start of work on an update.
3. The steps of the chain and where its middle is. With the toolchain shipped today there is a source file and a finished object and nothing common between them; a middle object needs steps of our own.
4. What a step reports as read. The shipped Clang reports the headers it opened and not the paths it searched and missed, so those must be worked out from the search list.
5. The final piece: a linked image is revoked by any change beneath it.
6. The commands, in the manner of `uci`, and the same through MCP.
7. Publishing the retained cache: the live branch and release assets, as ruled.

## 9. Questions for the owner

1. On an update, for which configurations does the system compile ahead: every platform and profile the package defines, or those asked for lately?
2. Until steps of our own exist there is no middle object, so the retained cache would hold finished pieces only and section 7 would have its first and third passes. Is that the right place to start, with the shipped Clang as the one step?
3. Are edits not yet committed in scope, as an overlay on a revision, or does the system deal in committed revisions only?
