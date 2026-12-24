"""Independent state transition oracle for 2 by 2 abstract classroom tables."""
def step(state,key,n,m):
    mode,r,c,i,marks=state;marks=list(marks)
    if key=="advance":return mode,r,c,(i+1)%(7 if mode=="table" else 3),tuple(marks)
    if mode=="review":return ("table","approved","closed")[i],r,c,0,tuple(marks)
    if i==0:r=(r+1)%n
    if i==1:r=(r-1)%n
    if i==2:c=(c+1)%m
    if i==3:c=(c-1)%m
    if i==4:
        pos=(r,c)
        if pos in marks:marks.remove(pos)
        else:marks.append(pos)
    return {5:"review",6:"closed"}.get(i,"table"),r,c,0,tuple(marks)
