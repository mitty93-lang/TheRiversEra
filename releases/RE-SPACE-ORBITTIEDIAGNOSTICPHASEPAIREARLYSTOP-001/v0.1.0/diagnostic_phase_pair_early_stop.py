from diagnostic_phase_pair_report_threshold import threshold
def finish(received,flips,erasures):
    cap=threshold(flips,erasures)
    counts=[0,0]
    erased=0
    for i,v in enumerate(received,1):
        if i>cap:return None
        if v is None:
            erased+=1
            if erased>erasures:return None
        elif type(v) is int and v in (0,1):
            counts[v]+=1
            if counts[v]>flips:return (i,v)
        else: return None
    return None
if __name__=="__main__":
    print(finish((1,1),1,1),finish((None,1,0,1),1,1))
