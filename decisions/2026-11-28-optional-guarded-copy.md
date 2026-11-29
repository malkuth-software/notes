# Optional: guarded copy of a Value whose copy may throw (2026-11-28, TEMPORARY)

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
