"""One program, one memory system, two kinds of core. Only the core changes."""
import argparse
import m5,os
WIDE=os.environ.get('WIDE','decode,rename,dispatch,issue,commit').split(',')
from m5.objects import *

p=argparse.ArgumentParser()
p.add_argument('isa',choices=('arm','x86'))
p.add_argument('core',choices=('inorder','ooo','ooo2'))
p.add_argument('program',nargs=argparse.REMAINDER)
a=p.parse_args()

kinds={'arm':{'inorder':ArmMinorCPU,'ooo':ArmO3CPU,'ooo2':ArmO3CPU},'x86':{'inorder':X86MinorCPU,'ooo':X86O3CPU,'ooo2':X86O3CPU}}
system=System(mem_mode='timing',mem_ranges=[AddrRange('2GB')],cache_line_size=64)
system.clk_domain=SrcClockDomain(clock='1GHz',voltage_domain=VoltageDomain())
system.cpu=kinds[a.isa][a.core]()
# The same width as the in-order core, so that only reordering differs in width terms.
if a.core=='ooo2':
    for k in WIDE:
        setattr(system.cpu,k+'Width',2)
class Level1(Cache):
    size='32KiB'; assoc=8; tag_latency=1; data_latency=2; response_latency=1; mshrs=8; tgts_per_mshr=16
class Level2(Cache):
    size='1MiB'; assoc=16; tag_latency=8; data_latency=8; response_latency=4; mshrs=24; tgts_per_mshr=16
system.icache=Level1(); system.dcache=Level1(); system.l2=Level2()
system.icache.cpu_side=system.cpu.icache_port; system.dcache.cpu_side=system.cpu.dcache_port
system.l2bus=L2XBar(); system.icache.mem_side=system.l2bus.cpu_side_ports; system.dcache.mem_side=system.l2bus.cpu_side_ports
system.l2.cpu_side=system.l2bus.mem_side_ports
system.membus=SystemXBar(); system.l2.mem_side=system.membus.cpu_side_ports
system.system_port=system.membus.cpu_side_ports
system.cpu.createInterruptController()
if a.isa=='x86':
    i=system.cpu.interrupts[0]
    i.pio=system.membus.mem_side_ports; i.int_requestor=system.membus.cpu_side_ports; i.int_responder=system.membus.mem_side_ports
system.mem_ctrl=MemCtrl(dram=DDR4_2400_8x8(range=system.mem_ranges[0]),port=system.membus.mem_side_ports)
system.workload=SEWorkload.init_compatible(a.program[0])
system.cpu.workload=Process(cmd=a.program); system.cpu.createThreads()
root=Root(full_system=False,system=system)
m5.instantiate()
e=m5.simulate()
print('stopped:',e.getCause(),'code',e.getCode())
