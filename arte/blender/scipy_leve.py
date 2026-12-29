import numpy as np
def borra(a,s): # gaussiana separável, sem biblioteca de fora
    r=int(s*3+1); k=np.exp(-(np.arange(-r,r+1)/max(s,.3))**2/2); k/=k.sum(); a=np.pad(a,((r,r),(0,0)),'edge'); a=sum(w*a[i:a.shape[0]-2*r+i] for i,w in enumerate(k)); a=np.pad(a,((0,0),(r,r)),'edge'); return sum(w*a[:,i:a.shape[1]-2*r+i] for i,w in enumerate(k)).astype('f4')
