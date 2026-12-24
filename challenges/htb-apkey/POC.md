# POC :  APKey

```python
import base64
from Crypto.Cipher import AES

def A(): return ["LmBf5G6h9j","3De3f4HbnK","hdKD7b87yb","85S94kFpV1","dCV4f5G90h","34Jnf8ku4F","ld7HV5F4d2","el0oY7gF54","lsKJt69jo8","Kju87F5dhk"][3]
def C(): return ["5d5d6Y","g7Fr3d","44r5T5","Hg6t89","FlEGyL","8iIi89","uiu445g","JJgF55","lhjko0","t53rfs"][4]
def E(): return ["TG7ygj","U8uu8i","gGtT56","84hYDG","ejhHy6","7ytr4E","j5jU87","HyeaX9","jd9Idu","kd546G"][7]
def F(): return ["JuFtt5","6HxWkw","ojG4es","yhngR4","fFdsEe","8878yu","h6h6y7","juJ8i9","sfrt46","ksid80"][1]
def H(): return ["8GGfdt","7654rF","09Hy24","56Gth6","hdgKj8","kdIdu8","kHtZuV","jHurf6","5tgfYt","kd9Iuy"][6]
def I(): return ["9GDFt6","83h736","kdiJ78","vcbGT6","rSE6qY","kFgde4","5drDr4","Y6ttr5","444w45","hjKd56"][4]

h=H(); a=A(); e=E(); i=I(); c=C(); f=F()
key="".join([h[0],a[8],e[5],i[4],h[1].lower(),h[4],h[3].lower(),h[3],h[0],a[8].lower(),a[8].lower(),i[0],c[3].lower(),f[3],f[0],c[0]])
s='1UlBm2kHtZuVrSE6qY6HxWkwHyeaX92DabnRFlEGyLWod2bkwAxcoc85S94kFpV1'
ct=base64.b64decode(s)
pt=AES.new(key.encode(),AES.MODE_ECB).decrypt(ct)
print(pt.decode().rstrip('\x0c'))
```

Output: `HTB{m0r3_0bfusc4t1on_w0uld_n0t_hurt}`
