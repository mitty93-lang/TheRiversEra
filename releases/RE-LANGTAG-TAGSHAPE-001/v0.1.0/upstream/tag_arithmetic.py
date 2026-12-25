import re
TAG=re.compile(r'[A-Za-z0-9]{1,8}(?:-[A-Za-z0-9]{1,8})*')
LANG=re.compile(r'[A-Za-z]{2,8}')
SCRIPT=re.compile(r'[A-Za-z]{4}')
REGION=re.compile(r'(?:[A-Za-z]{2}|[0-9]{3})')
VARIANT=re.compile(r'(?:[A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3})')

def core_shape(tag):
        if not TAG.fullmatch(tag) or len(tag)>128:
            return dict(input=tag,status="invalid-tag-tokenization",suggestion=None,findings=[])
        low=tag.lower()
        p=tag.split('-')
        if low.startswith('x-'):
            return dict(input=tag,status='private-use',suggestion=None,findings=[])
        if not LANG.fullmatch(p[0]):return dict(input=tag,status='outside-core-profile',suggestion=None,findings=[])
        slots=[('language',p[0].lower())];i=1
        if i<len(p) and SCRIPT.fullmatch(p[i]):slots.append(('script',p[i].title()));i+=1
        if i<len(p) and REGION.fullmatch(p[i]):slots.append(('region',p[i].upper()));i+=1
        while i<len(p) and VARIANT.fullmatch(p[i]):
            slots.append(('variant',p[i].lower()));i+=1
        if i<len(p):
            return dict(input=tag,status='outside-core-profile',suggestion=None,findings=[])
        if len({v for k,v in slots if k=='variant'})!=sum(k=='variant' for k,v in slots):
            return dict(input=tag,status='duplicate-variant',suggestion=None,findings=[])
        return {"input":tag,"status":"parsed-core-shape","roles":slots}
