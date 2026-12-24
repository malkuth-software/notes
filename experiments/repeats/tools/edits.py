"""Edit sets, one per cause. mkvar.py NAME SET... writes overlays/NAME from the unedited source."""
SV='llvm/include/llvm/ADT/SmallVector.h'
DM='llvm/include/llvm/ADT/DenseMap.h'
E={}
E['pushback']=[(SV,
"""    if (LLVM_UNLIKELY(this->size() >= this->capacity()))
      return growAndPushBack(Elt);
    std::memcpy(reinterpret_cast<void *>(this->end()), &Elt, sizeof(T));
    this->set_size(this->size() + 1);
""",
"""    const size_t Count = this->size();
    if (LLVM_UNLIKELY(Count >= this->capacity()))
      return growAndPushBack(Elt);
    std::memcpy(reinterpret_cast<void *>(this->begin() + Count), &Elt, sizeof(T));
    this->set_size(Count + 1);
""")]
E['emplace']=[(SV,
"""  void push_back(const T &Elt) {
    const T *EltPtr = reserveForParamAndGetAddress(Elt);
    ::new ((void *)this->end()) T(*EltPtr);
    this->set_size(this->size() + 1);
  }

  void push_back(T &&Elt) {
    T *EltPtr = reserveForParamAndGetAddress(Elt);
    ::new ((void *)this->end()) T(::std::move(*EltPtr));
    this->set_size(this->size() + 1);
  }
""",
"""  void push_back(const T &Elt) {
    const T *EltPtr = reserveForParamAndGetAddress(Elt);
    // Read the size once: constructing the element does not change it.
    const size_t Count = this->size();
    ::new ((void *)(this->begin() + Count)) T(*EltPtr);
    this->set_size(Count + 1);
  }

  void push_back(T &&Elt) {
    T *EltPtr = reserveForParamAndGetAddress(Elt);
    const size_t Count = this->size();
    ::new ((void *)(this->begin() + Count)) T(::std::move(*EltPtr));
    this->set_size(Count + 1);
  }
"""),(SV,
"""  template <typename... ArgTypes> reference emplace_back(ArgTypes &&... Args) {
    if (LLVM_UNLIKELY(this->size() >= this->capacity()))
      return this->growAndEmplaceBack(std::forward<ArgTypes>(Args)...);

    ::new ((void *)this->end()) T(std::forward<ArgTypes>(Args)...);
    this->set_size(this->size() + 1);
    return this->back();
  }
""",
"""  template <typename... ArgTypes> reference emplace_back(ArgTypes &&... Args) {
    // Read the size once: constructing the element does not change it.
    const size_t Count = this->size();
    if (LLVM_UNLIKELY(Count >= this->capacity()))
      return this->growAndEmplaceBack(std::forward<ArgTypes>(Args)...);

    T *Slot = this->begin() + Count;
    ::new ((void *)Slot) T(std::forward<ArgTypes>(Args)...);
    this->set_size(Count + 1);
    return *Slot;
  }
""")]
E['append']=[(SV,
"""      size_type NumInputs = std::distance(in_start, in_end);
      this->reserve(this->size() + NumInputs);
      this->uninitialized_copy(in_start, in_end, this->end());
      this->set_size(this->size() + NumInputs);
""",
"""      size_type NumInputs = std::distance(in_start, in_end);
      // Read the size once: reserving and copying do not change it.
      const size_t Count = this->size();
      this->reserve(Count + NumInputs);
      this->uninitialized_copy(in_start, in_end, this->begin() + Count);
      this->set_size(Count + NumInputs);
"""),(SV,
"""    const T *EltPtr = this->reserveForParamAndGetAddress(Elt, NumInputs);
    std::uninitialized_fill_n(this->end(), NumInputs, *EltPtr);
    this->set_size(this->size() + NumInputs);
""",
"""    const T *EltPtr = this->reserveForParamAndGetAddress(Elt, NumInputs);
    const size_t Count = this->size();
    std::uninitialized_fill_n(this->begin() + Count, NumInputs, *EltPtr);
    this->set_size(Count + NumInputs);
""")]
E['swap']=[(SV,
"""  this->reserve(RHS.size());
  RHS.reserve(this->size());

  // Swap the shared elements.
  size_t NumShared = this->size();
  if (NumShared > RHS.size()) NumShared = RHS.size();
  for (size_type i = 0; i != NumShared; ++i)
    std::swap((*this)[i], RHS[i]);

  // Copy over the extra elts.
  if (this->size() > RHS.size()) {
    size_t EltDiff = this->size() - RHS.size();
    this->uninitialized_copy(this->begin()+NumShared, this->end(), RHS.end());
    RHS.set_size(RHS.size() + EltDiff);
    this->destroy_range(this->begin()+NumShared, this->end());
    this->set_size(NumShared);
  } else if (RHS.size() > this->size()) {
    size_t EltDiff = RHS.size() - this->size();
    this->uninitialized_copy(RHS.begin()+NumShared, RHS.end(), this->end());
    this->set_size(this->size() + EltDiff);
    this->destroy_range(RHS.begin()+NumShared, RHS.end());
    RHS.set_size(NumShared);
  }
""",
"""  // Read each size once: reserving and swapping elements do not change them.
  const size_t LHSSize = this->size();
  const size_t RHSSize = RHS.size();
  this->reserve(RHSSize);
  RHS.reserve(LHSSize);
  // Read each buffer once, after the reserves that may move it.
  T *const LHSBegin = this->begin();
  T *const RHSBegin = RHS.begin();

  // Swap the shared elements.
  const size_t NumShared = std::min(LHSSize, RHSSize);
  for (size_type i = 0; i != NumShared; ++i)
    std::swap(LHSBegin[i], RHSBegin[i]);

  // Copy over the extra elts.
  if (LHSSize > RHSSize) {
    this->uninitialized_copy(LHSBegin + NumShared, LHSBegin + LHSSize,
                             RHSBegin + RHSSize);
    RHS.set_size(LHSSize);
    this->destroy_range(LHSBegin + NumShared, LHSBegin + LHSSize);
    this->set_size(NumShared);
  } else if (RHSSize > LHSSize) {
    this->uninitialized_copy(RHSBegin + NumShared, RHSBegin + RHSSize,
                             LHSBegin + LHSSize);
    this->set_size(RHSSize);
    this->destroy_range(RHSBegin + NumShared, RHSBegin + RHSSize);
    RHS.set_size(NumShared);
  }
""")]
E['entries']=[(DM,
"""    // Only update the state after we've grown our bucket space appropriately
    // so that when growing buckets we have self-consistent entry count.
    incrementNumEntries();
    return TheBucket;
""",
"""    // Only update the state after we've grown our bucket space appropriately
    // so that when growing buckets we have self-consistent entry count.
    // Growing moves the entries without changing their count, so the count
    // read above is still current.
    setNumEntries(NewNumEntries);
    return TheBucket;
""")]
