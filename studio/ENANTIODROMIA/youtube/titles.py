"""Optional track identifiers. No burned-in lettering and no inferred lyrics."""
from package import out,plan

def tc(samples):
    seconds,ms=divmod(round(samples/48),1000)
    return f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{ms:03}'

titles=[]
for i,t in enumerate(plan):
    start=t['start']+48000
    titles.append(f"{i+1}\n{tc(start)} --> {tc(start+6*48000)}\n{i+1:02}   {'乾坤震巽坎離艮兌'[i]}  ·  {t['title']}\n")
(out/'Track_titles.srt').write_text('\n'.join(titles),encoding='utf-8')
