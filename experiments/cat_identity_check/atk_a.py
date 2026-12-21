"""POST HOC. Coloration, level, hardware fingerprints, within-session positive control, background mixing, SNR gating."""
import sys; sys.path.insert(0,'/c')
from common import *; from pitch import *
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]; P=D_.perms(5000,99)
core=lambda c:c['x'][4000:-4000]; dur=lambda c:np.log(len(core(c))/8000)
def hd(c): return np.r_[c['x'][:3200],c['x'][-3200:]]
sam=lambda t:D_.sex[t[0]][0]==D_.sex[t[1]][0]; sit=lambda t:t[2][0]==t[3][0]
def test_(nm,f,extra=True):
    Xt=np.array([f(c) for c in test]);Xm=np.array([f(c) for c in metric])
    if Xt.ndim==1: Xt,Xm=Xt[:,None],Xm[:,None]
    B=D_.block(Xt,whitener(Xm,mc)); r=D_.acc(B,perm=P); s=D_.acc(B,filt=sam,perm=P); t=D_.acc(B,filt=sit,perm=P)
    p=lambda q:(q>=q[0]-1e-9).mean()
    print(f'{nm:46s} all {r[0]:.3f} p={p(r):.4f} | same-sex {s[0]:.3f} p={p(s):.4f} | same-situation {t[0]:.3f} p={p(t):.4f}',flush=True)
L=np.linspace(-1,1,20); L/=np.sqrt((L**2).sum())
def bandstat(lb): c=lb@C.T; return c
test_('0 plan vocal arm',lambda c:vocal(c['x']))
test_('0b plan vocal arm, no duration',lambda c:vocal(c['x'])[:-1])
test_('a1 SDs only (removes fixed filter / LTAS)',lambda c:summ(ceps(core(c)))[12:])
def dyn(c):
    k=ceps(core(c)); return np.r_[(k[2:]-k[:-2]).std(0),(k[5:]-k[:-5]).std(0)]
test_('a2 frame-to-frame change only',dyn)
def notilt(c):
    lb=logbands(core(c)); lb=lb-(lb@L)[:,None]*L; return summ(lb@C.T)[1:]
test_('a3 linear tilt removed from every frame',notilt)
def env(c):
    # residual after per-clip mean spectrum removed; joint shape: correlation of c0 with other coefs + skew
    k=ceps(core(c)); z=(k-k.mean(0))/(k.std(0)+1e-9); return np.r_[(z[:,:1]*z[:,1:]).mean(0),(z**3).mean(0)]
test_('a4 mean and SD removed, shape only',env)
def edge(c):
    k=ceps(core(c)); e=k[:,0]; pk=e.max(); q=(e>pk-25*np.log(10)/10*np.sqrt(20))&(e<pk-8*np.log(10)/10*np.sqrt(20)); 
    return summ(k[q]) if q.sum()>4 else summ(k)
test_('a5 frames 8-25 dB below the peak only',edge)
# level and hardware fingerprint
test_('h1 loudness only (core RMS dB)',lambda c:20*np.log10(core(c).std()+1))
test_('h2 handle RMS dB',lambda c:20*np.log10(hd(c).std()+1))
test_('h3 DC offset (handles, core)',lambda c:np.array([hd(c).mean(),core(c).mean()]))
test_('h4 zero-sample share in handles',lambda c:(hd(c)==0).mean())
test_('h5 peak / clipping',lambda c:np.array([np.log(np.abs(c['x']).max()),(np.abs(c['x'])>=.98*np.abs(c['x']).max()).mean()]))
test_('h6 low-order sample parity',lambda c:np.array([(c['x'].astype(int)%2).mean(),(c['x'].astype(int)%4==0).mean(),(c['x'].astype(int)%8==0).mean()]))
def floor(c):
    x=c['x'];F=frames(x);e=(F**2).sum(1);F=F[e<=np.quantile(e,.1)]; S=np.log((np.abs(np.fft.rfft(F,256))**2).mean(0)+1)[1:-1]
    S=S.reshape(-1); return np.array([S[i:i+6].mean() for i in range(0,126,6)])
test_('h7 noise-floor spectrum, quietest 10% frames',floor)
test_('h7b same, level removed',lambda c:(lambda q:(q-q.mean())[:-1])(floor(c)))
def fp(c): return np.r_[floor(c),(hd(c)==0).mean(),hd(c).mean(),np.log(hd(c).std()+1)]
test_('h8 combined hardware fingerprint',fp)
