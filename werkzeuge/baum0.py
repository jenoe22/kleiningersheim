import json,sys,glob
for n in ('tree_small_02','fir_sapling_medium'):
    g=json.load(open(f'{sys.argv[1]}/roh/mod/{n}/{n}.gltf'));print(n,[(x.get('name'),x.get('translation'),x.get('mesh')) for x in g['nodes']][:12])
    for m in g['meshes']: print(m['name'],[(p['material'],g['accessors'][p['attributes']['POSITION']]['count'],g['accessors'][p['indices']]['count']//3,g['accessors'][p['attributes']['POSITION']]['min'],g['accessors'][p['attributes']['POSITION']]['max']) for p in m['primitives']])
    print([(m['name'],m.get('alphaMode')) for m in g['materials']],[i['uri'] for i in g['images']])
