"""Independent menu transition oracle for the fictional response workflow."""
def step(state,key,n,counts):
    m,sec,i,ans=state;ans=list(ans)
    lengths={"section":7,"choice":counts[sec]+1,"review":3}
    if key=="advance":return m,sec,(i+1)%lengths[m],tuple(ans)
    if m=="choice":
        if i<counts[sec]:ans[sec]=i
        return "section",sec,0,tuple(ans)
    if m=="review":
        return ("section","approved","closed")[i],sec,0,tuple(ans)
    modes={0:"choice",4:"review",6:"closed"}
    if i==1:sec=(sec+1)%n
    if i==2:sec=(sec-1)%n
    if i==3:ans[sec]=None
    return modes.get(i,"section"),sec,i if i==5 else 0,tuple(ans)
