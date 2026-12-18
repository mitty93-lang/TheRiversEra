from diagnostic_phase_pair_survival import scenarios,PAIRS
def guaranteed_menu(scenarios,modes):
    cells={}
    for label,viable in zip(modes,scenarios,strict=True):
        cells[label]=cells.get(label,viable)&viable
    return min(map(len,cells.values()))
PARTITIONS={'none':(0,0,0),'first-ready':(1,1,0),'second-ready':(1,0,1),'both-ready':(1,0,0),'full':(0,1,2)}
def report():
    s=scenarios()
    return {p:{key:guaranteed_menu((s[p],s[(p[0],)],s[(p[1],)]),labels) for key,labels in PARTITIONS.items()} for p in PAIRS}
if __name__=="__main__":
    for p,row in report().items():print(tuple(j+1 for j in p),row)
