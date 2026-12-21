import re, unicodedata
TOKEN_RE = re.compile(r"[a-z0-9]+")
SUFFIXES = ("ingly","edly","ing","edly","ed","es","s")

def normalize(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower()

def stem(token):
    if len(token) <= 3: return token
    for suf in ("ing","edly","ed"):
        if token.endswith(suf) and len(token)-len(suf) >= 3:
            return token[:-len(suf)]
    if token.endswith("s") and not token.endswith("ss") and len(token) > 3:
        return token[:-1]
    return token

def tokenize(text, stopwords=frozenset(), do_stem=True):
    out=[]
    for tok in TOKEN_RE.findall(normalize(text)):
        if tok in stopwords: continue
        out.append(stem(tok) if do_stem else tok)
    return out

def ngrams(tokens, n=2):
    return [" ".join(tokens[i:i+n]) for i in range(max(0,len(tokens)-n+1))]

def levenshtein(a,b):
    if a==b: return 0
    if not a: return len(b)
    if not b: return len(a)
    prev=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        cur=[i]
        for j,cb in enumerate(b,1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca!=cb)))
        prev=cur
    return prev[-1]
