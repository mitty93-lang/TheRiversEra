def split(v,mean,center):
    within=between=0
    within+=sum((x-mean)**2 for x in v)
    between+=len(v)*(mean-center)**2
    return within,between
