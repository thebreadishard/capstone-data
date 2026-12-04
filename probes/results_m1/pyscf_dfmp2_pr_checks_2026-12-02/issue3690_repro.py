"""The reproduction of pyscf issue #3690 (VV10 Hessian with conv_tol_cpscf = 1e-10), run against a given pyscf tree.

usage: python issue3690_repro.py <pyscf source tree>
Counts the CPHF response calls and how many have a single right-hand side, as in the issue's table, so that PR #3708's
branch can be compared with master on the issue's own case.
"""
import sys
import time

sys.path.insert(0, sys.argv[1])
import pyscf
from pyscf import dft, lib

mol = pyscf.M(atom='''
O  0.0000  0.7375 -0.0528
O  0.0000 -0.7375 -0.1528
H  0.8190  0.8170  0.4220
H -0.8190 -0.8170  1.4220''', basis='def2-svp', max_memory=4000, verbose=0)
mf = dft.RKS(mol, xc='0*PBE,0*PBE')
mf.nlc = 'vv10'
mf.grids.atom_grid = (3, 6)
mf.nlcgrids.atom_grid = (20, 86)
mf.conv_tol_cpscf = 1e-10
mf.kernel()

calls = []
gen_response = mf.gen_response


def counting_gen_response(*args, **kwargs):
    vind = gen_response(*args, **kwargs)

    def wrapped(dm1):
        calls.append(dm1.shape[0])
        return vind(dm1)
    return wrapped


mf.gen_response = counting_gen_response
start = time.perf_counter()
hessian = mf.Hessian().kernel()
print(f"pyscf {pyscf.__file__}, {lib.num_threads()} threads")
print(f"hessian: {time.perf_counter() - start:.1f} s, {len(calls)} response calls, "
      f"{sum(1 for n in calls if n == 1)} of them with a single right-hand side; |H| = {abs(hessian).sum():.10f}")
