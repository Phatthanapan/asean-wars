import sys,numpy as np
from PIL import Image
k,w=[np.asarray(Image.open(f'{sys.argv[1]}_{t}.png').convert('RGB')).astype(float) for t in 'kw']
bg=w[2,2]-k[2,2]; a=np.clip(1-((w-k)/bg).mean(2),0,1); c=np.where(a[...,None]>.01,(k-k[2,2]*(1-a[...,None]))/np.maximum(a[...,None],.01),0)
Image.fromarray(np.dstack([np.clip(c,0,255),a*255]).astype('uint8')).save(sys.argv[1]+'.png')
