import numpy as np
from PIL import Image
a=np.asarray(Image.open('/tmp/id.png')).astype(float).copy(); s=1024/700; Y,X=np.mgrid[:1024,:1024]/s
a[Y<149,3]=0; a[(Y<181)&((X<280)|(X>420)),3]=0
c=a[...,:3]/255; l=c.mean(2,keepdims=True); mx=c.max(2); sat=((mx-c.min(2))/np.maximum(mx,.01))[...,None]; k=np.clip((sat-.28)/.25,0,1)
skin=l*np.array([1.0,.95,.90])*.92; c=skin*(1-k)+np.clip(l+(c-l)*1.25,0,1)*k; iv=np.clip((l-.55)/.2,0,1)*(1-k); c=c*(1-iv)+np.clip(l*np.array([1.0,.95,.86]),0,1)*iv
c=np.clip(c*1.22,0,1); c=c*.6+c*c*(3-2*c)*.4; a[...,:3]=c*255
im=Image.fromarray(a.astype('uint8')); cx,cy=350*s,352*s; im.transform((1024,1024),Image.AFFINE,(1,0,cx-512,0,1,cy-512)).save('/tmp/icut.png')
