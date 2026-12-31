"""Post hoc search for a case in which targeted selection loses."""
from itertools import combinations
from random import Random
from .targeted import Certificates, simulate


def main():
    rng = Random(46132)
    for i in range(20000):
        n = rng.randint(6,11)
        g = [0]*n
        for a,b in combinations(range(n),2):
            if rng.random()<.33:
                g[a] |= 1<<b
                g[b] |= 1<<a
        d = 15
        q = p = (1<<n)-1-d
        t = rng.randint(1,15)
        z = Certificates(g,t,p,d,q)
        initial = z.exact(p|d) ^ z.exact(p)
        if not initial:
            continue
        for hidden in range(16):
            x = simulate(z,p|hidden,initial,'nominal')
            y = simulate(z,p|hidden,initial,'local')
            if x[0]>y[0]:
                print('trial',i,'rows',g,'p=q',p,'d',d,'t',t,'open_hidden',hidden,
                      'initial',initial,'nominal',x,'local',y)
                return
    print('no reversal in search')


if __name__=='__main__':
    main()
