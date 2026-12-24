# Brief: MIR.Order

Program 3 of MIR (`planning/MIR.md`, section 4.3). Parents: MIR.Core. Tree: `mir/order/` in malkuth-software/stx_build. Integrator branch: `mir/order`. Starts when MIR.Core builds in the yard.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

MIR is a compiler system in which every piece of work, from lexing one file to linking one program, is an answer to a question, produced on demand by a producer and stored with what it observed. A producer frequently needs other answers that do not exist yet. Construct the execution substrate that makes this cheap: tasks that run ordinary straight-line code on stacks of their own, park in the middle of that code when they must wait, cost no thread while parked, and resume on any worker; a scheduler that runs ready tasks on a fixed group of workers in priority order; and the running of external programs as tasks. MIR.Base, the database, is built directly on this program and decides what to run; this program decides nothing about meaning. It knows no questions, no files and no compiler.

The property to preserve above all: the results of a computation built on this program are independent of the number of workers, of which worker runs which task, and of the order in which simultaneously ready tasks run. The objective to optimize: the wall-clock time of a graph of coarse tasks (each from tens of microseconds to seconds of work, tens of thousands alive at once, most of them parked) with the processor never idle while a task is ready.

Write in the MIR dialect and under the conventions of section 2 of `briefs/core.md`, which bind this program unchanged. Three modules in inheritance order: `task`, `schedule`, `process`.

## 2. The modules

### 2.1 `task`

A task is an entry function `void (*)(TaskRun&)` with one argument pointer, executing on a stack of its own through MIR.Core `context`. A `Task` record holds its identity (`Id<Task>`), state (ready, running, parked, finished), priority (an unsigned 64-bit number, larger first, with submission sequence breaking ties), its `Context`, its stack (a `Range` of a stated size class: 256 KiB by default, 4 MiB for tasks that declare deep work), a private `Arena` released when the task finishes, a cancellation flag, the events it waits on, and the nanoseconds it has run. Task records and stacks are pooled and reused; a recycled stack keeps at most 64 KiB committed.

An `Event` is a one-shot completion signal: unsignalled, then signalled forever. It holds a word of state and the list of tasks parked on it. `event_signal` moves every waiter whose whole wait is now satisfied to the ready state. Within a running task, `wait_all(events)` returns at once if all are signalled and otherwise parks the task until they are; `wait_any(events)` likewise for the first; `yield()` returns the task to the ready state behind its peers of equal priority. Each returns `interrupted` if the task's cancellation flag is set, at entry or on resumption; a cancelled task releases what it holds and returns from its entry function. Parking switches from the task's stack to the worker's own; signalling an event from any thread, task or not, is permitted. There is no other way to wait: nothing in a task may block the thread it runs on.

### 2.2 `schedule`

A `Scheduler` owns a fixed worker group (MIR.Core `WorkerGroup`), a bound on live tasks, and the pools. `submit(entry, argument, priority, stack_class)` creates a ready task and returns its handle and its completion event, or `limit`. Each worker holds a priority heap of ready tasks guarded by a `Lock`; a worker runs the highest task of its own heap, and when that heap is empty takes the highest task of another worker's heap, scanning victims from a position that advances per worker. A task made ready by a signal goes to the heap of the worker that last ran it. An idle worker parks through the parking lot and is woken by a submission or a signal; no worker spins beyond a brief bound. `drive(event)` runs on the calling thread until the event is signalled and returns; if every worker is idle, no external program is running and the event is unsignalled, it returns `busy` with the list of parked tasks, which is the backstop behind the cycle detection that MIR.Base performs before any task parks.

`cancel(task)` sets the flag and readies the task if parked. The scheduler reports, at each task's completion, the nanoseconds it ran, for the cost records of the layer above; this number reaches no result.

Provide a second mode for tests, `shuffle(seed)`, on one worker, in which the next task is chosen among the ready ones by a fixed-seed generator regardless of priority, so that a test can replay any interleaving exactly and explore many.

### 2.3 `process`

Run an external program as a task-visible operation: `run(command)` takes the program path, the arguments, the complete environment (nothing is inherited), the working directory, the bytes for standard input, and a bound on captured output; it returns an event and, when signalled, the exit code or terminating signal and the captured standard output and standard error as bytes in the caller's arena. The operating system's waits and pipe reads block, so each live child is served by one helper thread that blocks on its behalf and signals the event; this is the same mechanism on every system, and the number of live children is bounded by a stated limit beyond which `run` waits on an event of its own. Cancellation of the waiting task kills the child. Staging a working directory with only the declared inputs is the business of MIR.Build, not of this module.

## 3. Tests and the done-when

Write generators, on MIR.Core `test`, of task graphs: random directed acyclic graphs in which each task waits on the events of its predecessors, combines their results with its own number by a non-commutative function, and signals; graphs with cycles of waits; graphs with cancellation at a random point; graphs mixing in external programs (the test binary re-executing itself in a child role). Judge classes of fault: the combined result of every acyclic graph is identical at 1, 2, 4 and 8 workers and under a thousand shuffle seeds; a cyclic graph ends in `busy` naming exactly the tasks on the cycle and never hangs; after cancellation no task remains parked, every stack and record is back in its pool and every child is dead; a parked task holds no worker, shown by ten thousand parked tasks on two workers completing a graph; no ready task waits while a worker is idle, shown by a counter the scheduler keeps in the test build; stack overflow in a task faults. Run all of it under the address and undefined-behaviour sanitizers, with the fibre announcements of MIR.Core `context` active.

Provide the tool `mir-order`, which runs a generated graph of a given size and seed at a given worker count and prints the result digest, the wall time and the scheduler's counters.

Order is done when, in the yard, built by the seed for x86-64 Linux natively and AArch64 Linux under emulation: every test above passes with and without sanitizers; two clean builds give identical bytes; and on a generated graph of 100,000 tasks the measured overhead per task (submit, one park, one resume, finish) is reported, with the objective of keeping it under two microseconds on the build host.

## 4. Order of work

`task` is first and is one coder's work together with the event; `schedule` follows it and may begin against the `task` header; `process` is independent of `schedule`'s internals and begins when the header exists. The test generators are a piece of their own, begun at once. Give each coder one module at a time with its section of this brief, section 2 of `briefs/core.md` and the owner's direction above.

MIR.Base's integrator is your first user and will start as soon as you build; publish `task.hpp` and `schedule.hpp` to `main` as early as they are stable and tell that integrator when their declarations change. The integrator alone builds, in the yard on the NUC through the slot queue (`mir/boot/YARD.md`). Nothing is compiled on the laptop. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of the done-when; a tie over whether something belongs in Order or in another program.
