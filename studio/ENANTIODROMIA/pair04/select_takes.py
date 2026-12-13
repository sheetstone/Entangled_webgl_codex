from sources import *
picks=dict(Mountain=sys.argv[1],Lake=sys.argv[2])
takes={v['name']:v for v in read(ROOT/'candidates.json') if picks[v['name']]==v['take']}
assert len(takes)==2
dump(ROOT/'selection.json',takes)
