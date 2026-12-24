import unittest
import numpy as np
from scipy.stats import nbinom,binom
from scipy.special import logsumexp
from .model import P,Q,K,nodes,regional,linkage,average,fusion
from .run import inputs,tile,batch
from .generator import simulate,FAMILIES
from voidbench_v02.study import simulate as original
from .analyze import auc,thresholds


class Study(unittest.TestCase):
    def test_generator(self):
        for f in FAMILIES:
            record=simulate(f,133,332)
            for a,b in zip(record[:3],original(f,133,332)[:3]):
                np.testing.assert_array_equal(a,b)
            mask=record[2].reshape(2,15,15)
            for world in mask:
                rate=np.where(world,.95*record[4],.95)
                np.testing.assert_allclose((record[5]/rate)*rate,record[5])
            self.assertTrue(np.all(inputs(f,133,332)[2]<=inputs(f,133,332)[3]))

    def test_patches(self):
        self.assertEqual(P.shape,(41,25))
        self.assertEqual(len(np.unique(P,axis=0)),41)
        self.assertEqual(tile(np.ones((15,15))).sum(),225)

    def test_likelihood(self):
        # Independent SciPy PMF enumeration, including nuisance marginalisation.
        y=np.arange(25)+6
        e=np.linspace(10,30,25)
        h=np.arange(25)%5
        got=regional(y[None],e[None],3)[0]
        audit=linkage(h[None],4)[0]
        def direct(mult):
            g,w=nodes(3,.18)
            u,l=nodes(3,.16)
            mu=e[None,None,:]*mult*g[:,None,None]*u[None,:,None]
            pmf=nbinom.logpmf(y,K,K/(K+mu))
            return logsumexp(w+logsumexp(pmf+l[None,:,None],axis=1).sum(1))
        for i,q in enumerate(Q):
            for j in [0,24,25,40]:
                mult=np.where(P[j],q,1.)
                self.assertAlmostEqual(got[i,j],direct(mult)-direct(1.),places=9)
                ref=(binom.logpmf(h,4,.95*mult)-binom.logpmf(h,4,.95)).sum()
                self.assertAlmostEqual(audit[i,j],ref,places=9)

    def test_zero_information(self):
        h=np.arange(25)[None]%5
        a=linkage(h,4)
        np.testing.assert_allclose(fusion(a*0,a),average(a))
        np.testing.assert_allclose(linkage(h*0,0),0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            linkage(np.full((1,25),5),4)
        with self.assertRaises(ValueError):
            regional(np.ones((1,25)),np.zeros((1,25)))

    def test_twins(self):
        b=batch(('edge',0,6,333))
        np.testing.assert_array_equal(b[:,0,2:10],b[:,1,2:10])
        self.assertEqual(auc(b[:,0,2],b[:,1,2]),.5)
        self.assertEqual(auc(np.ones(3),np.zeros(4)),1.)

    def test_all_tied(self):
        z=np.ones((3,4000,14))
        np.testing.assert_array_equal(thresholds(z),np.ones(14))

    def test_replay(self):
        from .run import ROOT
        bits=np.unpackbits(np.fromfile(ROOT/'decisions.bin',dtype=np.uint8).reshape(-1,2),
                           axis=1,bitorder='little')[:,:14]
        self.assertEqual(bits.shape,(160000,14))
        np.testing.assert_array_equal(bits[:40000,:2].sum(0),[21821,20330])
        np.testing.assert_array_equal(bits[:40000,2:10],bits[60000:100000,2:10])
