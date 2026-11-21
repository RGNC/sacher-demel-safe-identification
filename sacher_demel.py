#!/usr/bin/env python3
"""Sacher--Demel homage manuscript: two-branch theorem and P-system verification.

Python >= 3.10; standard library only. All generated evolution rules have
ordinary multiset-rewriting LHS and targets on adjacent membrane boundaries.
The P-system is deterministic in the worked example: at every step, the
union of all enabled rule instances is feasible and is the unique maximal
rule multiset (no competing consumed objects).
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import product


def capacity(B: int, a: int, c: int) -> int:
    """Maximum distinguishable candidates, allowing either group to be empty."""
    if min(B, a, c) < 0:
        raise ValueError("Budgets must be nonnegative")
    a, c = min(a, B), min(c, B)
    return (1 << a) + (1 << c) - (1 << max(0, a + c - B))


def criterion(B: int, a: int, c: int, n_a: int, n_c: int) -> bool:
    """Exact adaptive AND nonadaptive feasibility for two subtrees."""
    if min(B, a, c, n_a, n_c) < 0:
        return False
    if not (n_a or n_c):
        return True
    return (n_a <= (1 << min(a, B)) and
            n_c <= (1 << min(c, B)) and
            n_a + n_c <= capacity(B, a, c))


def make_codes(B: int, a: int, c: int, n_a: int, n_c: int):
    """Construct fixed signatures using minimally overlapping subcubes."""
    if not criterion(B, a, c, n_a, n_c):
        return None
    a, c = min(a, B), min(c, B)
    support_a = (1 << a) - 1
    support_c = ((1 << c) - 1) << (B - c)

    def submasks(mask):
        ans = []
        s = mask
        while True:
            ans.append(s)
            if s == 0:
                return ans
            s = (s - 1) & mask

    qa = set(submasks(support_a))
    qc = set(submasks(support_c))
    only_a = sorted(qa - qc)
    only_c = sorted(qc - qa)
    shared = sorted(qa & qc)
    left_a = max(0, n_a - len(only_a))
    left_c = max(0, n_c - len(only_c))
    assert left_a + left_c <= len(shared)
    chosen_a = only_a[:n_a] + shared[:left_a]
    chosen_c = only_c[:n_c] + shared[left_a:left_a + left_c]
    assert len(chosen_a) == n_a and len(chosen_c) == n_c
    assert len(set(chosen_a + chosen_c)) == n_a+n_c
    assert (lambda w:w.bit_count())(0 if not chosen_a else __import__('functools').reduce(int.__or__,chosen_a)) <= a
    assert (lambda w:w.bit_count())(0 if not chosen_c else __import__('functools').reduce(int.__or__,chosen_c)) <= c
    return chosen_a, chosen_c


@lru_cache(None)
def adaptive_exact(n_a: int, n_c: int, B: int, a: int, c: int) -> bool:
    """Independent exhaustive binary decision-tree recursion, by group counts."""
    if n_a+n_c <= 1:
        return True
    if B == 0:
        return False
    for qa in range(n_a+1):
        for qc in range(n_c+1):
            if qa+qc == 0 or qa+qc == n_a+n_c:
                continue
            dx,dy=int(qa>0),int(qc>0)
            if dx > a or dy > c:
                continue
            rem_a,rem_c = a-dx,c-dy
            if (adaptive_exact(qa,qc,B-1,rem_a,rem_c) and
                adaptive_exact(n_a-qa,n_c-qc,B-1,rem_a,rem_c)):
                return True
    return False


@dataclass(frozen=True)
class Rule:
    region: int
    lhs: tuple[tuple[str,int], ...]
    rhs: tuple[tuple[int,str,int], ...]
    label: str


def rule(region:int,lhs:list[str],rhs:list[tuple[int,str,int]],label:str)->Rule:
    return Rule(region,tuple(sorted(Counter(lhs).items())),tuple(rhs),label)


def build_psystem(n_a:int,n_c:int,B:int,codes:list[int]):
    """Region indices: skin=0; hub=1; branches A,C=2,3; leaves=4+i."""
    n=n_a+n_c
    membership=[0]*n_a+[1]*n_c
    group_leaves=[list(range(n_a)),list(range(n_a,n))]
    rules:list[Rule]=[]
    for t in range(B):
        pools=[[i for i in group_leaves[g] if codes[i]>>t&1] for g in range(2)]
        rules.append(rule(0,[f'q{t}','D0'],[(1,f'q{t}',1)],f'root request {t}'))
        rhs=[]
        for g in range(2):
            if pools[g]:rhs.append((1,f'route{t}_g{g}',1))
            else:rhs.append((1,f'hubbit{t}_g{g}_0',1))
        rules.append(rule(1,[f'q{t}'],rhs,f'route to branches {t}'))
        for g in range(2):
            if not pools[g]:continue
            group_region=2+g
            rules.append(rule(1,[f'route{t}_g{g}',f'Dg{g}'],
                              [(group_region,f'greq{t}_g{g}',1)],f'to branch {t}:{g}'))
            N=1<<((len(group_leaves[g])-1).bit_length())
            local_index={i:j for j,i in enumerate(group_leaves[g])}
            rhs=[]
            for idx in range(N):
                if idx>=len(group_leaves[g]):
                    rhs.append((group_region,f'node{t}_g{g}_{N+idx}_0',1))
                    continue
                i=group_leaves[g][idx]
                if i in pools[g]:rhs.append((group_region,f'leafreq{t}_i{i}',1))
                else:rhs.append((group_region,f'node{t}_g{g}_{N+idx}_0',1))
            rules.append(rule(group_region,[f'greq{t}_g{g}'],rhs,
                              f'branch fanout {t}:{g}'))
            for i in pools[g]:
                idx=local_index[i]
                rules.append(rule(group_region,[f'leafreq{t}_i{i}',f'Dl{i}'],
                                  [(4+i,f'probe{t}_i{i}',1)],f'to leaf {t}:{i}'))
                for bit in [0,1]:
                    rules.append(rule(4+i,[f'probe{t}_i{i}',f'h{bit}',f'Ul{i}'],
                                      [(4+i,f'h{bit}',1),
                                       (group_region,f'node{t}_g{g}_{N+idx}_{bit}',1)],
                                      f'leaf reply {t}:{i}:{bit}'))
            for k in range(N-1,0,-1):
                for va,vb in product((0,1),repeat=2):
                    rules.append(rule(group_region,
                                      [f'node{t}_g{g}_{2*k}_{va}',f'node{t}_g{g}_{2*k+1}_{vb}'],
                                      [(group_region,f'node{t}_g{g}_{k}_{va|vb}',1)],
                                      f'branch OR {t}:{g}:{k}:{va}{vb}'))
            for bit in [0,1]:
                rules.append(rule(group_region,[f'node{t}_g{g}_1_{bit}',f'Ug{g}'],
                                  [(1,f'hubbit{t}_g{g}_{bit}',1)],
                                  f'branch return {t}:{g}:{bit}'))
        for va,vb in product((0,1),repeat=2):
            rules.append(rule(1,[f'hubbit{t}_g0_{va}',f'hubbit{t}_g1_{vb}','U0'],
                              [(0,f'ans{t}_{va|vb}',1)],f'hub OR and return {t}:{va}{vb}'))
        for bit in [0,1]:
            rules.append(rule(0,[f'ans{t}_{bit}'],[(-1,f'ans{t}_{bit}',1)],
                              f'emit answer {t}:{bit}'))
    for i in range(n):
        g=membership[i];gr=2+g
        rules.extend([
            rule(0,[f's{i}','D0'],[(1,f's{i}',1)],f'service skin {i}'),
            rule(1,[f's{i}',f'Dg{g}'],[(gr,f's{i}',1)],f'service hub {i}'),
            rule(gr,[f's{i}',f'Dl{i}'],[(4+i,f's{i}',1)],f'service branch {i}'),
            rule(4+i,[f's{i}','z',f'Ul{i}'],[(4+i,'z',1),(gr,f'ack{i}',1)],f'service leaf {i}'),
            rule(gr,[f'ack{i}',f'Ug{g}'],[(1,f'ack{i}',1)],f'service branch return {i}'),
            rule(1,[f'ack{i}','U0'],[(0,f'ack{i}',1)],f'service hub return {i}'),
            rule(0,[f'ack{i}'],[(-1,f'ok{i}',1)],f'service emit {i}'),
        ])
    assert all(sum(v for _,v in r.lhs)<=3 for r in rules)
    parent={0:-1,1:0,2:1,3:1}
    parent.update({4+i:2+membership[i] for i in range(n)})
    assert all((target==r.region or target==parent.get(r.region) or
                parent.get(target)==r.region) for r in rules
               for target,_,_ in r.rhs), "Non-adjacent communication"
    return rules,membership


def simulate(n_a:int,n_c:int,B:int,codes:list[int],secret:int):
    n=n_a+n_c
    rules,membership=build_psystem(n_a,n_c,B,codes)
    state={i:Counter() for i in range(-1,n+4)}
    union=[0,0]
    for i,code in enumerate(codes):union[membership[i]]|=code
    state[0]['D0']=B+n
    state[1]['U0']=B+n
    for g in (0,1):
        count=(n_a,n_c)[g]
        s=union[g].bit_count()
        state[1][f'Dg{g}']=s+count
        state[2+g][f'Ug{g}']=s+count
    for i,code in enumerate(codes):
        state[2+membership[i]][f'Dl{i}']=1+code.bit_count()
        state[4+i][f'Ul{i}']=1+code.bit_count()
        state[4+i][f'h{int(i==secret)}']=B
        state[4+i]['z']=1
    for t in range(B):state[0][f'q{t}']=1

    def evolve(maxsteps=200):
        for step in range(maxsteps):
            active=[]
            consumed={reg:Counter() for reg in state}
            for r in rules:
                if all(state[r.region][x]>=c for x,c in r.lhs):
                    active.append(r)
                    consumed[r.region].update(dict(r.lhs))
            if not active:return step
            for reg in state:
                if not consumed[reg]<=state[reg]:
                    raise AssertionError(('resource conflict',step,reg))
            nextstate={reg:state[reg]-consumed[reg] for reg in state}
            for r in active:
                for reg,x,c in r.rhs:nextstate[reg][x]+=c
            state.update(nextstate)
        raise AssertionError('simulation did not halt')

    phase1=evolve()
    for t in range(B):
        expected=codes[secret]>>t&1
        assert state[-1][f'ans{t}_{expected}']==1
        assert state[-1][f'ans{t}_{1-expected}']==0
    for i in range(n):state[0][f's{i}']+=1
    phase2=evolve()
    assert all(state[-1][f'ok{i}']==1 for i in range(n))
    assert all(state[1][f'Dg{g}']==0 for g in (0,1))
    assert all(state[2+g][f'Ug{g}']==0 for g in (0,1))
    return phase1,phase2,len(rules)


def verify():
    # Fully independent adaptive-search vs three-inequality theorem.
    cases=0
    for B in range(5):
        for a in range(B+1):
            for c in range(B+1):
                for na in range(7):
                    for nc in range(7-na):
                        if na+nc==0:continue
                        observed=adaptive_exact(na,nc,B,a,c)
                        expected=criterion(B,a,c,na,nc)
                        assert observed==expected, (B,a,c,na,nc,observed,expected)
                        if expected:
                            cs=make_codes(B,a,c,na,nc)
                            assert cs is not None
                        cases+=1
    print(f'{cases} two-group instances: adaptive search == exact criterion')
    # Finite-capacity exhaustive recursion checked independently.
    for B in range(5):
        for a,c in product(range(B+1), repeat=2):
            feasible=max(na+nc for na in range(1, min(1<<B,7)+1)
                         for nc in range(min(1<<B,7)-na+1)
                         if adaptive_exact(na,nc,B,a,c))
            assert feasible==min(7,capacity(B,a,c))
    print('All maximum-capacity values B<=4 verified (up to 7 hypotheses)')
    assert capacity(3,2,2)==6
    assert criterion(3,2,2,3,3)
    assert not criterion(3,2,2,4,3)
    a,c=make_codes(3,2,2,3,3)
    codes=a+c
    print('3+3 signatures:',[f'{x:03b}' for x in codes],
          'branch supports:',[f'{(a[0]|a[1]|a[2]):03b}',f'{(c[0]|c[1]|c[2]):03b}'])
    for hidden in range(6):
        diagnostic,services,rulecount=simulate(3,3,3,codes,hidden)
        print(f'Hidden leaf {hidden}: {diagnostic} diagnosis steps, {services} service steps; {rulecount} rules')
    print('All maximally-parallel test executions and 6 service outputs verified.')

if __name__=='__main__':
    verify()
