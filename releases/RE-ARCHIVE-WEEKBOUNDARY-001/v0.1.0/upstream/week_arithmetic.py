from datetime import date,timedelta

def first_monday(y):
    jan4=date(y,1,4)
    return jan4-timedelta(days=jan4.weekday())

def to_week(d):
    if not 1600<=d.year<=9900: raise ValueError("calendar years 1600 through 9900 supported")
    y=d.year
    if d<first_monday(y): y-=1
    elif d>=first_monday(y+1): y+=1
    w,k=divmod((d-first_monday(y)).days,7)
    return y,w+1,k+1

def from_week(y,w,k):
    if not 1599<=y<=9901 or not 1<=w<=53 or not 1<=k<=7: raise ValueError("invalid week components")
    x=first_monday(y)+timedelta(days=7*(w-1)+k-1)
    if x>=first_monday(y+1) or not 1600<=x.year<=9900: raise ValueError("week does not exist or calendar date outside range")
    return x
