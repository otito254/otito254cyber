from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64

lib = open("/home/scop/.hermes/cache/scratch/htb-jigsaw/mobile_jigsaw/apk_extract/lib/arm64-v8a/libmenascyber.so","rb").read()
rodata = lib[0x588:0x588+0x60]

def to_signed(b):
    return b - 256 if b >= 128 else b

def rR_kotlin(v, c):
    # Kotlin: (byte)((v >> c) | (v << (8 - c))), v is signed byte
    c &= 7
    return ((v >> c) | (v << (8 - c))) & 0xFF   # v signed; Python >> matches Kotlin arithmetic

def tB(i, p):
    # i, p are unsigned byte arrays (0..255); Kotlin casts XOR result to (byte) then rR(signed)
    out = []
    for k in range(len(i)):
        x = (i[k] ^ p[k % len(p)]) & 0xFF       # (byte)(i[i2]^p[...])
        out.append(rR_kotlin(to_signed(x), 3))
    return bytes(out)

def BYTE(arr):
    return bytes(b & 0xFF for b in arr)

def randfunc2(src, key, m):
    # Native AArch64 randFunc2: dst[i] = rotr8(src[i]^key[i], 3) -- verify rotation direction below
    return bytes(((src[k] ^ key[k]) >> 3 | (src[k] ^ key[k]) << 5) & 0xFF for k in range(m))

# ---------- parttwo (Kotlin piecesOf, signed rR) ----------
oB1 = BYTE([96, 61, -21, 16, 21, -54, 113, -66, 43, 115, -82, -16, -123, 125, 119, -127, 31, 53, 44, 7, 59, 97, 8, -41, 45, -104, 16, -93, 9, 20, -33, -12])
oB2 = BYTE([-96, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
xP1 = BYTE([90, 107, 124, -115, -98, -81, -80, -63, -46, -29, -12, 5, 22, 39, 56, 73])
xP2 = BYTE([26, 43, 60, 77, 94, 111, 112, -127, -110, -93, -76, -59, -42, -25, -8, 9])
parttwo_1 = tB(oB1, xP1)
parttwo_2 = tB(oB2, xP2)

# ---------- partone (Kotlin shuffle, unaffected by signed issue) ----------
hardcodedKey = bytes((i + 1) % 256 for i in range(32))
hardcodedIV  = bytes((i + 10) % 256 for i in range(16))
def det_shuffle(inp, shift):
    return bytes(inp[(i + shift) % len(inp)] for i in range(len(inp)))
partoneKey = det_shuffle(hardcodedKey, 5)
partoneIV  = det_shuffle(hardcodedIV, 3)

# ---------- partthree (native) ----------
partthreeKey = randfunc2(rodata[0x00:0x20], rodata[0x40:0x60], 32)
partthreeIV  = randfunc2(rodata[0x20:0x30], rodata[0x30:0x40], 16)

combinedKey = partoneKey[:8] + parttwo_1[:8] + partthreeKey[:16]
combinedIV  = partoneIV[:4]  + parttwo_2[:4]  + partthreeIV[:8]

print("partoneKey[:8] :", partoneKey[:8].hex())
print("partoneIV[:4]  :", partoneIV[:4].hex())
print("parttwo_1      :", parttwo_1.hex())
print("parttwo_1[:8]  :", parttwo_1[:8].hex())
print("parttwo_2      :", parttwo_2.hex())
print("parttwo_2[:4]  :", parttwo_2[:4].hex())
print("partthreeKey   :", partthreeKey.hex())
print("partthreeIV    :", partthreeIV.hex())
print("combinedKey    :", combinedKey.hex(), "len", len(combinedKey))
print("combinedIV     :", combinedIV.hex(), "len", len(combinedIV))

enc_b64 = 'aZ/KF0GsnN81j5XStQyKz3vXtktTVN5zFqy5lwTmub6fx5w70c+p08O0OWcn/9nh'
enc = base64.b64decode(enc_b64)
pt = AES.new(combinedKey, AES.MODE_CBC, combinedIV).decrypt(enc)
try:
    pt = unpad(pt, 16)
except ValueError:
    pass
print("DECRYPTED:", pt)
