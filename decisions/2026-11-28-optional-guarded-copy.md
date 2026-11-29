# Optional: guarded copy of a Value whose copy may throw (2026-11-28)

Owner (relayed by the GUI.Forms coordinator): "we can do (b) for now,
temporarily. but later, we can do a, and maybe we can change the variant
type. my reasons for inhibiting the larger refactors are the same as for
today: i wanted to minimize the count of custom types and instead to
overload the generic type."

What changes (stxlib claude/optional-clone, include/stxlib/optional.hpp):
in a translation unit built with exceptions (and an STXlib that records
them), stxlib::Optional<Value> is copyable when Value's copy constructor
exists but may throw. The copy runs inside a gate (invoke_callback): an
exception ends the process through fail_fast with the gate's record
(std::bad_alloc gives out_of_memory), so the copy stays noexcept and the
optional is never half-built. clone() runs the same copy through
call_as_result and returns the exception's record as its failure.
FallibleCopy declarations (Utf8String, Vector, gui_forms::String) still
take precedence in clone(). Without exceptions nothing changes: such a
Value is not copyable.

Why: GUI.Forms holds about a dozen record types in optionals whose copies
hold std::vector, std::variant or std::string (BindingValue, SurfaceMaterial,
PropertyDescriptor, ...). Giving each its own noexcept copy (option a)
makes it lose aggregate initialisation and touches records the C ABI
marshals; the owner prefers to overload the generic type for now.

Temporary: to be replaced by option (a), per-record noexcept copies with
clone(), together with a design for the BindingValue variant. GUI.Forms
keeps those 13 types as std::optional until then
(gui_forms tools/refactor/optional_rewrite/THE_13.md). Remove the guarded
path when that pass lands. Supersedes nothing; refines
2026-11-16-vocabulary-copy for Values outside the owned vocabulary.

## Amended 2026-11-28: one behaviour with and without exceptions

Owner, on the first version (relayed by the GUI.Forms coordinator): "this
should technically be combined. they should share one behavior. stxlib
merely introduced a correctness rigidity that we eventually intended to
extend- provided it was not costy."

The first version (520c06f) admitted throwing-copy Values only in
translation units with exceptions, so the class differed between settings
(an ODR hazard for a program mixing them). Replaced by 63165f4:

- optional.hpp has no exception-dependent branch. A Value whose copy
  constructor may throw is copyable in every build; copy, copy assignment
  and value_or stay noexcept; clone() admits it.
- The copy goes, as a function pointer, to one non-template guard compiled
  once in STXlib (src/core/optional_copy.cpp). With STXLIB_EXCEPTIONS ON
  that file is built with exceptions (STXLIB_EXCEPTION_RECORDER) and runs
  the copy in a gate: invoke_callback fails fast with the record
  (bad_alloc: out_of_memory); call_as_result gives clone() the record as
  its failure. With OFF it is built without; nothing throws, and a failed
  allocation already fails fast in the allocator, the same outcome.
- Cost: one indirect call per copy of such a Value. Nothrow-copyable and
  trivially copyable Values are unchanged.

Still the owner's "(b) for now": option (a) and the BindingValue variant
remain the later pass (THE_13.md).

What extending STXlib's no-exceptions rigidity to GUI.Forms would cost
(counted 2026-11-28 on gui_forms claude/optional-string, for a later
decision; not started):

- About 2,160 throw sites in src (74 more in inline header code). By type:
  invalid_argument 1,301, out_of_range 268, logic_error 261, length_error 85,
  runtime_error 62, bad_alloc 48. 414 public comments document a throw:
  each is an API contract to turn into a result, a refusal or fail-fast.
- 589 try blocks and 676 catch handlers in src. 72 of the handlers are in
  the C ABI (src/abi), the boundary that turns exceptions into gf_status;
  only 2 ABI sites use STXlib's gates so far. They would become the gates'
  no-exception form (direct calls) once nothing below them throws.
- gui_forms::String throws std::invalid_argument for ill-formed UTF-8 at
  construction (2 sites); it would need a checked factory returning a
  result, while the implicit constructors keep a fail-fast or replacing
  rule.
- The std containers at the public surface (std::string about 1,835 and
  std::vector uses in the census) report exhaustion by std::bad_alloc.
  Without exceptions that becomes the allocator's fail-fast, which already
  matches the owned vocabulary's copy rule (2026-11-16); no signature
  changes, since the membrane keeps the std types.
- gui_forms_tests has about 1,200 catch handlers that check thrown
  contracts; they would move to checking results or death tests.
