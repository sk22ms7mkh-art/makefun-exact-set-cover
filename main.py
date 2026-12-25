import sys
sys.setrecursionlimit(1000000)
def solve_one(U, masks):
    full=(1<<U)-1
    if full==0: return 0
    # dedupe, drop empty, drop dominated (subset of another)
    masks=list({m for m in masks if m})
    masks.sort(key=lambda m:-m.bit_count())
    kept=[]
    for m in masks:
        if any(m & ~k == 0 for k in kept): continue
        kept.append(m)
    masks=kept
    union=0
    for m in masks: union|=m
    if union!=full: return -1
    # greedy upper bound
    uncovered=full; ub=0
    while uncovered:
        m=max(masks, key=lambda x:(x&uncovered).bit_count())
        uncovered&=~m; ub+=1
    best=[ub]
    # element -> masks covering it
    by_elem=[[] for _ in range(U)]
    for m in masks:
        mm=m
        while mm:
            lsb=mm&-mm; by_elem[lsb.bit_length()-1].append(m); mm^=lsb
    max_cover=max(m.bit_count() for m in masks)
    from functools import lru_cache
    seen={}
    def dfs(uncovered, chosen):
        if uncovered==0:
            if chosen<best[0]: best[0]=chosen
            return
        # lower bound
        lb=(uncovered.bit_count()+max_cover-1)//max_cover
        if chosen+lb>=best[0]: return
        prev=seen.get(uncovered)
        if prev is not None and prev<=chosen: return
        seen[uncovered]=chosen
        # branch on uncovered element with fewest covering masks (MRV)
        mm=uncovered; cand=None
        while mm:
            lsb=mm&-mm; e=lsb.bit_length()-1; mm^=lsb
            c=by_elem[e]
            if cand is None or len(c)<len(cand):
                cand=c
                if len(c)<=2: break
        # try masks covering most uncovered first
        for m in sorted(cand, key=lambda x:-(x&uncovered).bit_count()):
            dfs(uncovered & ~m, chosen+1)
    dfs(full,0)
    return best[0]
def main():
    data=list(map(int, sys.stdin.buffer.read().split()))
    if not data: return
    it=iter(data); T=next(it); out=[]
    # index-based parse for speed/simplicity
    idx=1
    for _ in range(T):
        if idx>=len(data): break
        U=data[idx]; M=data[idx+1]; idx+=2; masks=[]
        for _ in range(M):
            k=data[idx]; idx+=1; mask=0
            for j in range(k):
                mask|=1<<data[idx]; idx+=1
            masks.append(mask)
        out.append(str(solve_one(U,masks)))
    sys.stdout.write("\n".join(out))
if __name__=="__main__": main()
