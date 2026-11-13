# Owner decision, 2026-11-13: floating point, locals, mutability

Given in chat to the STXlib coordinator on 2026-11-13, after B1-5 set
StrictC's exclusions as a second column. The quoted text is the owner's
words; the list under it is how the plan applies them, open to the owner's
correction.

> so. we have floating point, static locals, local variables.
>
> Floating point is formally verifiable, but substantially more expensive to
> reason about. the only thing that we must forbid for floating point is
> that it can leak. its not forbidden- its just well bounded.
>
> What some verification systems actually prohibit is taking pointers to
> local variables that might escape their lifetime. some also ban *mutable*
> local variables. we will by no means be banning local variables let alone
> static ones. as for mutability, Im on the edge. i dont like inherently
> difficult programming styles, and i think enforcing mandatory
> non-mutability is not a good principle. enforcing it for key inputs or
> anything we expect to NOT be mutable is a better approach, but how to
> enforce this with minimal intrusion is the key.

Applied:
- **Floating point is allowed and well bounded.** What is forbidden is
  leaking. The coordinator's reading, open to correction: a floating-point
  result never leaves a function outside its stated domain (no unannounced
  NaN or infinity, stated range and error), the floating-point environment
  (rounding mode, exception flags) is never changed or left changed, and
  where cross-host results are promised they are bit-identical. Proofs of
  floating-point code are expected to cost more; that is recorded, not
  avoided.
- **Local variables and static locals are allowed.**
- **Forbidden:** a pointer or reference to a local that can escape the
  local's lifetime.
- **No mandatory immutability.** Immutability is enforced where it is
  intended (key inputs, and anything expected not to change), with minimal
  intrusion. How to enforce it is put to the owner as options.
- **For B1** (`planning/stages/B1.md`): StrictC's exclusions for floating
  point, static locals and taking the address of locals are recorded in
  their column but are not counted as distance to close when house style
  permits them. Escaping local addresses, and floating point that leaks,
  are counted.
- These are house-style matters. They are raised as a proposal against
  `HOUSE_STYLE.md` on notes main, not edited there by this programme.

## Enforcing intended immutability (later the same day)

Options put: (1) read-only by type plus an advisory check; (2) read-only by
type only; (3) in proofs only. The owner:

> accepted on the question.

Applied, option 1:
- STXlib's vocabulary makes views read-only by default; writing through one
  needs an explicitly mutable type. Key inputs cross as read-only types, so
  the signature states the intent.
- An advisory clang-tidy check (`misc-const-correctness`) reports locals and
  parameters that are never written but not declared `const`. It never asks
  for mutable code to become immutable. The integrator runs it with each
  fold and reports what it finds; it does not fail the build.

## Subnormals (later the same day)

After the exhaustive math check found pow(double) off by 1 ulp on 6 of 20M
subnormal results (inherited from stx_auxlib b6e330a), and the coordinator
asked whether to fix the kernel or state a separate limit:

> well i dont allow subnormals in general.

Applied, open to the owner's correction:
- STXlib's numeric code does not produce or accept subnormal values. A
  result that would be subnormal is returned as zero of the same sign, and a
  subnormal input is treated as zero of its sign. This is done in software,
  in our functions; the floating-point environment's flush-to-zero and
  denormals-are-zero modes are never set, since changing the environment is
  a leak (the floating-point rule above).
- Each function's stated domain and accuracy contract says so, and the
  exhaustive checks verify the flush exactly over the subnormal range
  instead of measuring ulp there. pow's inherited subnormal gap is closed by
  this, not by a separate limit.
- It is proposed for HOUSE_STYLE.md on notes main with the other
  floating-point rules.

## Disciplined IEEE floating point (later the same day)

After discussing fixed point, block floating point, software floating point
(Berkeley SoftFloat), exact accumulators, and Kahan's and Shewchuk's work
(error-free transformations, expansion arithmetic, adaptive predicates):

> technically we are already at fast math speed just about, even with it
> turned off- because we found our own novel way to do it. I accept this.
> yes, lets write it up, and look at the primitives and eval/reduc order.
> importantly, types are the same, and we dont concern ourselves with other
> people's math- what they give us or do with it.

Applied:
- **Disciplined IEEE is accepted** as the floating-point direction: hardware
  float and double at full speed, made reproducible by discipline (no
  contraction, no fast-math, owned math, no environment changes, no
  subnormals) rather than by software floating point. The owner notes our
  own math already runs at about fast-math speed with fast-math off.
- **Types stay the same:** float and double. No new floating-point types.
- **Other people's math is not our concern:** what foreign code passes us
  or does with our values is theirs. The discipline governs our own code.
- **To be written up** (seat sb1), for the owner: the rules as house style;
  the owned primitives (error-free transformations: TwoSum, FastTwoSum,
  TwoProduct by explicit FMA or Dekker split; expansion arithmetic;
  compensated summation; adaptive exact predicates); and a stated rule for
  evaluation and reduction order.
