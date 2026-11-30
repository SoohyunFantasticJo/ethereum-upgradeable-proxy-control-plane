"""
Replicated from src/analysis/keccak_pure.py in release v11.0.

MIT License

Copyright (c) 2026 The Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
# Minimal pure-Python Keccak-256 implementation for offline artifact tests.
ROT = [
 [0, 36, 3, 41, 18],
 [1, 44, 10, 45, 2],
 [62, 6, 43, 15, 61],
 [28, 55, 25, 21, 56],
 [27, 20, 39, 8, 14],
]
RC = [
0x0000000000000001,0x0000000000008082,0x800000000000808A,0x8000000080008000,
0x000000000000808B,0x0000000080000001,0x8000000080008081,0x8000000000008009,
0x000000000000008A,0x0000000000000088,0x0000000080008009,0x000000008000000A,
0x000000008000808B,0x800000000000008B,0x8000000000008089,0x8000000000008003,
0x8000000000008002,0x8000000000000080,0x000000000000800A,0x800000008000000A,
0x8000000080008081,0x8000000000008080,0x0000000080000001,0x8000000080008008]
MASK=(1<<64)-1

def rol(x,n):
    if n==0:return x&MASK
    return ((x<<n)|(x>>(64-n)))&MASK

def keccak_f(s):
    for rc in RC:
        c=[s[x]^s[x+5]^s[x+10]^s[x+15]^s[x+20] for x in range(5)]
        d=[c[(x-1)%5]^rol(c[(x+1)%5],1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                s[x+5*y]^=d[x]
        b=[0]*25
        for x in range(5):
            for y in range(5):
                b[y+5*((2*x+3*y)%5)] = rol(s[x+5*y], ROT[x][y])
        for x in range(5):
            for y in range(5):
                s[x+5*y] = b[x+5*y] ^ ((~b[(x+1)%5+5*y]) & b[(x+2)%5+5*y])
        s[0]^=rc

def keccak256(data:bytes)->bytes:
    rate=136
    msg=bytearray(data)
    msg.append(0x01)
    while len(msg)%rate != rate-1:
        msg.append(0)
    msg.append(0x80)
    s=[0]*25
    for off in range(0,len(msg),rate):
        block=msg[off:off+rate]
        for i,b in enumerate(block):
            s[i//8]^=b<<((i%8)*8)
        keccak_f(s)
    out=bytearray()
    while len(out)<32:
        for i in range(rate):
            out.append((s[i//8]>>((i%8)*8))&0xff)
            if len(out)==32:return bytes(out)
        keccak_f(s)
    return bytes(out)

if __name__=='__main__':
    print(keccak256(b'').hex())
    print(keccak256(b'UPGRADER_ROLE').hex())
