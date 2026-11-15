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

## The appliance image, and the audit's reach (later the same day)

> yes. appliance image. our appliance image is hardened and tightened down.
> it runs more than one program, possibly, as registered targets, its
> essentially a minimal server/fat client setup. our supervisor program can
> start a program in foreground or a server, having downloaded it from the
> web or it being included on the drive. updating services for said program
> can exist. the key is that it is essentially meant for field terminals,
> industrial programs, etc. they need to run fast, windows CE style. it also
> can host minimal servers. think a program that hosts a radio. so
> essentially openWRT configuration/ease of use, but not a router, more a
> utility machine.

Applied:
- The appliance image is a hardened, locked-down utility machine for field
  terminals and industrial programs: a minimal server and fat-client host.
  It runs one or more registered targets; the supervisor starts each as a
  foreground program or as a server, from the drive or downloaded from the
  web, with update services for those programs. It can host minimal servers
  (for example a program that hosts a radio). It must run fast, in the
  manner of Windows CE. Configuration and ease of use are OpenWRT-like
  (LuCI-style), without being a router.
- sb2's minimal-host scope (`planning/stages/C-minimal-host.md`) is revised
  against this before it goes into the roadmap.

On audit B ("standard-library capabilities obtained versus needed"):

> no. that's not quite what i mean. i also mean things they dont call, that
> we might someday. that includes for example search algos.

Applied: audit B covers the whole standard library (C++ and C), including
facilities nothing calls yet but that STXlib may someday need (search
algorithms, for example), not only what GUI.Forms and its programs call.

On the math idea (region-specific kernels):

> the math stuff i say start a worker to experiment on now. region specific
> kernels are more of interest to me. i want to be able to keep it fast and
> flat.

Applied: a math worker is started now to experiment with region-specific
kernels for STXlib's math (pow, sin, cos, exp, log and others), aiming for
fast and flat: no slow fallback paths, an even cost across the domain.

## What "hardened" means (later the same day)

On the roadmap's hardening (a jail per target, rctl, pf, Capsicum):

> hardened and tighten does not mean jails or capsicum. i know it seems
> like it does but hear me out. attack surface minimization and appliance
> surface minimization are, in fact, the same thing.

Applied: the appliance image is hardened by minimising its surface: as
little code, as few components, services, daemons, devices, open ports,
accounts and configuration knobs as the utility machine needs, and nothing
else in the image. Hardening is subtraction, not added confinement
machinery: no jails, no Capsicum, no rctl as the means of hardening. sb2's
scope (`planning/stages/C-minimal-host.md`) and roadmap milestone M4 are
revised to this.
