# Owner decision, 2026-11-15: constrain the mission; audit and roadmap to 1.0

Given in chat to the STXlib coordinator on 2026-11-15, during the pause of
all seats. The quoted text is the owner's words; the list under it is how
the plan applies them, open to the owner's correction.

> i have decided to constrain our mission. since we are not doing full
> freestanding only minimally customhost(i dont know what the formal
> terminology is for that). To constrain the c++ solving to only the
> minimally useful approaches. Not full formal verification. Not today.
> full formal is Beyond 1.0. To fully audit the stxlib conversion's house
> style compliance and std::lib capabilities it would be good to obtain,
> that it has obtained. To determine if there is a platform variance to
> anything we will likely call as an audit of what gui.forms as well as
> programs based on it may want. so that STXlib not only governs current
> discretionary abberation but also other functions part of standard
> libraries.
>
> I want an audit and a roadmap therefore towards 1.0, and then to resume
> coders.

Applied:
- **Freestanding is constrained** to a minimal custom host: the FreeBSD
  appliance as a small, single-purpose host image (FreeBSD's own name for
  this kind of build is NanoBSD-style; elsewhere "appliance image"), not a
  general freestanding runtime. What C2 keeps for 1.0 is set by the roadmap.
- **Verification is constrained** to the minimally useful approaches before
  1.0: exhaustive checks where the domain allows, the census, and targeted
  proofs of the modules written for it. Full formal verification is beyond
  1.0.
- **An audit before more coding**, in three parts:
  1. STXlib's house-style compliance, all code, main and pending branches;
  2. the standard-library capabilities STXlib has obtained, and those it
     should obtain for GUI.Forms and the programs built on it;
  3. platform variance in everything GUI.Forms and those programs are likely
     to call, so STXlib governs not only today's divergences but the other
     standard-library functions too.
- **A roadmap to 1.0** from the audit; the coders resume on it afterwards.
