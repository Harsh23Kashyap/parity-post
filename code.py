"""Finite list decoder using Sima/Raviv/Bruck indicator parities, Eq.3."""
ORDER=('f0','h0','f1','h1','f2')

def field_spec(n):
    moduli={'f0':2*n,'f1':n*n,'f2':n*n*n,'h0':3,'h1':2*n}
    return {name:{'modulus':moduli[name],'bits':(moduli[name]-1).bit_length()} for name in ORDER}

def signature(x):
    n=len(x);f0=f1=f2=h0=h1=0
    for i in range(1,n):
        if x[i-1:i+1]=='10':
            f0+=i;f1+=i*(i+1)//2;f2+=i*(i+1)*(2*i+1)//6
        elif x[i-1:i+1]=='01':
            h0+=1;h1+=i*(i+1)//2
    return {'f0':f0%(2*n),'f1':f1%(n*n),'f2':f2%(n*n*n),'h0':h0%3,'h1':h1%(2*n)}

def parents(y):
    result=set();m=len(y)
    for i in range(m+1):
        for a in '01':
            first=y[:i]+a+y[i:]
            for j in range(i+1,m+2):
                for b in '01':result.add(first[:j]+b+first[j:])
    return sorted(result)

def receive(y,n,transmitted):
    """Bob receives Y,n and field/value pairs; no deletion mask or original X."""
    assert len(y)==n-2
    pool=parents(y);initial=len(pool);steps=[]
    spec=field_spec(n)
    for field,value in transmitted:
        pool=[candidate for candidate in pool if signature(candidate)[field]==value]
        steps.append({'field':field,'value':value,'payload_bits':spec[field]['bits'],
                      'remaining':len(pool),'examples':pool[:8]})
        if len(pool)==1:break
    return {'initial_candidates':initial,'steps':steps,'decoded':pool[0] if len(pool)==1 else None,
            'total_bits':sum(s['payload_bits']+1 for s in steps),'rounds':len(steps)}
