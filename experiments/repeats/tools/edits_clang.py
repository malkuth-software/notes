from edits import E
TL='clang/lib/Lex/TokenLexer.cpp'
E['tokenlexer']=[(TL,
"""  // Get the next token to return.
  Tok = Tokens[CurTokenIdx++];
  if (IsReinject)
    Tok.setFlag(Token::IsReinjected);

  bool TokenIsFromPaste = false;

  // If this token is followed by a token paste (##) operator, paste the tokens!
  // Note that ## is a normal token when not expanding a macro.
  if (!isAtEnd() && Macro &&
      (Tokens[CurTokenIdx].is(tok::hashhash) ||
       // Special processing of L#x macros in -fms-compatibility mode.
       // Microsoft compiler is able to form a wide string literal from
       // 'L#macro_arg' construct in a function-like macro.
       (PP.getLangOpts().MSVCCompat &&
        isWideStringLiteralFromMacro(Tok, Tokens[CurTokenIdx])))) {
""",
"""  // Get the next token to return. Tok is the caller's token, not part of this
  // lexer, so copying into it leaves the members read here unchanged: read
  // them once, before the copy.
  const Token *const NextTok = Tokens + CurTokenIdx + 1;
  const bool NextIsAtEnd = CurTokenIdx + 1 == NumTokens;
  const bool InMacro = Macro != nullptr;
  Tok = Tokens[CurTokenIdx++];
  if (IsReinject)
    Tok.setFlag(Token::IsReinjected);

  bool TokenIsFromPaste = false;

  // If this token is followed by a token paste (##) operator, paste the tokens!
  // Note that ## is a normal token when not expanding a macro.
  if (!NextIsAtEnd && InMacro &&
      (NextTok->is(tok::hashhash) ||
       // Special processing of L#x macros in -fms-compatibility mode.
       // Microsoft compiler is able to form a wide string literal from
       // 'L#macro_arg' construct in a function-like macro.
       (PP.getLangOpts().MSVCCompat &&
        isWideStringLiteralFromMacro(Tok, *NextTok)))) {
""")]
TKH='clang/include/clang/Basic/TokenKinds.h'; TKC='clang/lib/Basic/TokenKinds.cpp'
E['annotation']=[(TKH,
"""/// Return true if this is any of tok::annot_* kinds.
bool isAnnotation(TokenKind K);
""",
"""/// Return true if this is any of tok::annot_* kinds. Defined here so that
/// callers see that it reads nothing but \\p K.
inline bool isAnnotation(TokenKind K) {
  switch (K) {
#define ANNOTATION(X) case annot_ ## X: return true;
#include "clang/Basic/TokenKinds.def"
  default:
    break;
  }
  return false;
}
"""),(TKC,
"""bool tok::isAnnotation(TokenKind Kind) {
  switch (Kind) {
#define ANNOTATION(X) case annot_ ## X: return true;
#include "clang/Basic/TokenKinds.def"
  default:
    break;
  }
  return false;
}

""","")]
DC='clang/lib/AST/Decl.cpp'
E['builtinid']=[(DC,
"""  unsigned BuiltinID = 0;

  if (const auto *ABAA = getAttr<ArmBuiltinAliasAttr>()) {
    BuiltinID = ABAA->getBuiltinName()->getBuiltinID();
  } else if (const auto *BAA = getAttr<BuiltinAliasAttr>()) {
    BuiltinID = BAA->getBuiltinName()->getBuiltinID();
  } else if (const auto *A = getAttr<BuiltinAttr>()) {
    BuiltinID = A->getID();
  }

  if (!BuiltinID)
    return 0;

  // If the function is marked "overloadable", it has a different mangled name
  // and is not the C library function.
  if (!ConsiderWrapperFunctions && hasAttr<OverloadableAttr>() &&
      (!hasAttr<ArmBuiltinAliasAttr>() && !hasAttr<BuiltinAliasAttr>()))
    return 0;
""",
"""  // A builtin carries one of the attributes below. Fetch the attribute list
  // once: nothing between here and its last use changes it.
  if (!hasAttrs())
    return 0;
  const AttrVec &Attrs = getAttrs();

  unsigned BuiltinID = 0;

  if (const auto *ABAA = getSpecificAttr<ArmBuiltinAliasAttr>(Attrs)) {
    BuiltinID = ABAA->getBuiltinName()->getBuiltinID();
  } else if (const auto *BAA = getSpecificAttr<BuiltinAliasAttr>(Attrs)) {
    BuiltinID = BAA->getBuiltinName()->getBuiltinID();
  } else if (const auto *A = getSpecificAttr<BuiltinAttr>(Attrs)) {
    BuiltinID = A->getID();
  }

  if (!BuiltinID)
    return 0;

  // If the function is marked "overloadable", it has a different mangled name
  // and is not the C library function.
  if (!ConsiderWrapperFunctions && hasSpecificAttr<OverloadableAttr>(Attrs) &&
      (!hasSpecificAttr<ArmBuiltinAliasAttr>(Attrs) &&
       !hasSpecificAttr<BuiltinAliasAttr>(Attrs)))
    return 0;
""")]
SO='clang/lib/Sema/SemaOverload.cpp'
E['kindrank']=[(SO,
"""  if (ICS1.getKindRank() < ICS2.getKindRank())
    return ImplicitConversionSequence::Better;
  if (ICS2.getKindRank() < ICS1.getKindRank())
    return ImplicitConversionSequence::Worse;
""",
"""  const unsigned Rank1 = ICS1.getKindRank();
  const unsigned Rank2 = ICS2.getKindRank();
  if (Rank1 < Rank2)
    return ImplicitConversionSequence::Better;
  if (Rank2 < Rank1)
    return ImplicitConversionSequence::Worse;
""")]
TY='clang/lib/AST/Type.cpp'; TB='clang/lib/AST/TemplateBase.cpp'
E['profile']=[(TY,
"""  ID.AddInteger(unsigned(epi.Variadic) + (epi.RefQualifier << 1) +
                (epi.ExceptionSpec.Type << 3));
  ID.Add(epi.TypeQuals);
  if (epi.ExceptionSpec.Type == EST_Dynamic) {
    for (QualType Ex : epi.ExceptionSpec.Exceptions)
      ID.AddPointer(Ex.getAsOpaquePtr());
  } else if (isComputedNoexcept(epi.ExceptionSpec.Type)) {
    epi.ExceptionSpec.NoexceptExpr->Profile(ID, Context, Canonical);
  } else if (epi.ExceptionSpec.Type == EST_Uninstantiated ||
             epi.ExceptionSpec.Type == EST_Unevaluated) {
""",
"""  // epi is not part of ID, so adding to ID leaves it unchanged: read the
  // exception specification kind once.
  const ExceptionSpecificationType EST = epi.ExceptionSpec.Type;
  ID.AddInteger(unsigned(epi.Variadic) + (epi.RefQualifier << 1) + (EST << 3));
  ID.Add(epi.TypeQuals);
  if (EST == EST_Dynamic) {
    for (QualType Ex : epi.ExceptionSpec.Exceptions)
      ID.AddPointer(Ex.getAsOpaquePtr());
  } else if (isComputedNoexcept(EST)) {
    epi.ExceptionSpec.NoexceptExpr->Profile(ID, Context, Canonical);
  } else if (EST == EST_Uninstantiated || EST == EST_Unevaluated) {
"""),(TB,
"""                               const ASTContext &Context) const {
  ID.AddInteger(getKind());
  switch (getKind()) {
""",
"""                               const ASTContext &Context) const {
  // This argument is not part of ID: read its kind once.
  const ArgKind Kind = getKind();
  ID.AddInteger(Kind);
  switch (Kind) {
""")]
