"""Full 160-tick comparisons on hand-authored fixtures only."""
import inspect
import random
import unittest
from unittest.mock import patch
import search
from handover import handover, unpack
from handover_phase import State, packet_seed
from handover_runner import World, ARMS, run_fixture, validate_manifest
from handover_score import score, validate_rows, descriptive


def fixture():
    req=tuple((-1,-1,0,1)[(3*(z%40)+5*(z//40)+(z%40)*(z//40)%7)%4] for z in range(1600))
    start=tuple(z for z in range(1600) if req[z]<0)[:16:2]
    rng=random.Random("explicit fixture only")
    return World(req,start,frozenset(range(0,1600,20)),tuple(rng.random() for _ in range(1280)))


def oracle(world,arm,b,seeds):
    """Instrument the pinned original loop, changing only handoff, silence and observation."""
    src=inspect.getsource(search.run)
    def replace(old,new):
        nonlocal src
        assert src.count(old)==1, old
        src=src.replace(old,new)
    replace("            if loss:\n                live = range(2, 8)",
            """            old_masks = tuple(masks)
            for i in (0,1):
                masks[i] = handover(old_masks,i,pos[i],arm,b,seed=seeds[i])
                know[i],blocked[i],gap[i] = unpack(masks[i],i)""")
    replace("elif mode in 'FRTU':","elif mode in 'FRTU' and t < 80:")
    replace("        if frames is not None:\n            frames.append((pos[:], targets, set(first)))",
            """        observed.append((State(tuple(pos),tuple(masks),frozenset(first)),
                             tuple(trace[-8:]),tuple((i,z) for z,i in first.items() if z not in prior)))
        prior = set(first)""")
    replace("    trace = []","    trace = []\n    prior = set()")
    replace("    assert all((know[i] <= first.keys() for i in live))","    # false packet claims permitted")
    observed=[]
    scope=dict(vars(search),State=State,handover=handover,unpack=unpack,
               arm=arm,b=b,seeds=seeds,observed=observed)
    exec(compile(src,"fixture_oracle","exec"),scope)
    class Fake:
        def __init__(self, seed): self.feed=iter(world.draws)
        def shuffle(self,out): out[:]=world.requirements
        def sample(self,pool,k): return list(world.start) if k==8 else sorted(world.targets)
        def random(self): return next(self.feed)
    with patch("search.random.Random",Fake):
        scope["run"](0,"T",False)
    return observed


class FullRunnerTests(unittest.TestCase):
    def test_original_mode_t_all_arms(self):
        world=fixture()
        results,prefix,history=run_fixture(world,(21,22),capture=True)
        self.assertEqual(len(results),len(ARMS))
        for arm,b in ARMS:
            expected=oracle(world,arm,b,(21,22))
            self.assertEqual(prefix+history[(arm,b)],tuple(expected),(arm,b))
            row=results[(arm,b)]
            self.assertEqual(row["cells"],len(expected[-1][0].visited-expected[79][0].visited))
            self.assertEqual(row["accepted"]+row["blocked"],1280)
        self.assertEqual(run_fixture(world,(21,22))[0],results)

    def test_packet_seeds_paired_across_all_arms(self):
        seed_pair=tuple(packet_seed("fixture-label",999, i) for i in (0,1))
        seen=[]
        import handover_runner as runner
        real=runner.replace_newcomers
        def observe(state,arm,b,seeds):
            seen.append((arm,b,tuple(seeds)))
            return real(state,arm,b,seeds)
        with patch("handover_runner.replace_newcomers", side_effect=observe):
            run_fixture(fixture(),seed_pair)
        self.assertEqual(seen,[(a,b,seed_pair) for a,b in ARMS])
        self.assertEqual(seed_pair,tuple(packet_seed("fixture-label",999,i) for i in (0,1)))

    def test_full_bootstrap_and_distinct_outcomes(self):
        # Synthetic IDs only. Two maps per stratum, paired increments
        # 20 or 60 cells in each. The 4-draw binomial has 1/16 of mass at
        # either extreme, so adjusted percentile endpoints must be 1,3.
        keys=[5000,5001,15000,15001]
        rows=[]
        for i,s in enumerate(keys):
            base=dict(cells=200,targets=10,pre_targets=2,final_targets=12,
                      accepted=1200,blocked=80,newcomer=(1,)*80,packets=(0,0))
            arms={a:dict(base) for a in ARMS}
            inc=20 if i%2==0 else 60
            arms[("FULL",0)].update(cells=200+inc,targets=8,final_targets=10)
            arms[("NEAR",100)].update(cells=200+inc,targets=7,final_targets=9)
            rows.append((s,arms))
        result=score(rows,keys,[],bootstrap_seed=1,per_stratum=2)
        self.assertEqual(result["P1"],(2.,1.,3.,"SUPPORTED"))
        self.assertEqual(result["P2"],(.6,.3,.9,"SUPPORTED"))
        d=descriptive(rows,keys,[],per_stratum=2)["all"]["actual_target_contrasts"]
        self.assertEqual(d["P1"],-2.)
        self.assertEqual(d["direct"],-3.)
        self.assertEqual(d["P2"],-1.6)

    def test_manifest_and_scorer_faults(self):
        # IDs are artificial scorer keys; make_world is never called.
        keys=[5000,15000]
        base=dict(cells=200,targets=10,pre_targets=2,final_targets=12,accepted=1200,
                  blocked=80,newcomer=(1,)*80,packets=(0,0))
        rows=[]
        for s in keys:
            arms={arm:dict(base) for arm in ARMS}
            for arm in (("FULL",0),("NEAR",100)):
                arms[arm]["cells"]=240
            rows.append((s,arms))
        validate_rows(rows,keys,[],1)
        result=score(rows,keys,[],bootstrap_seed=1,replicates=240,per_stratum=1)
        self.assertEqual(descriptive(rows,keys,[],per_stratum=1)["all"]["actual_target_contrasts"]["P1"],0.)
        self.assertEqual(result["P1"],(2.,2.,2.,"SUPPORTED"))
        self.assertEqual(result["P2"][-1],"SUPPORTED")
        for bad in (rows[:1],[rows[0],rows[0]],[(5001,rows[0][1]),rows[1]]):
            with self.assertRaises(ValueError): validate_rows(bad,keys,[],1)
        for bad in ([5000,5000],[0,15000],[5000,70000],[5000,5001]):
            with self.assertRaises(ValueError): validate_manifest(bad,[],1)
        with self.assertRaises(ValueError): validate_manifest(keys,[5000],1)
        for field,value in (("cells",-1),("targets",81),("targets",True),("accepted",1199),("blocked",-1),("pre_targets",2.0),
                            ("final_targets",13),("newcomer",(2,)*79)):
            mutated={k:dict(v) for k,v in rows[0][1].items()}
            mutated[("NONE",0)][field]=value
            with self.assertRaises(ValueError):
                validate_rows([(keys[0],mutated),rows[1]],keys,[],1)


if __name__=="__main__": unittest.main()
