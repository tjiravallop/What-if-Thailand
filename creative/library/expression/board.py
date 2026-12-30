def board(p):
    p.add_script_tag(path='placement-board.js')
    result=p.evaluate('placementBoard')
    from pathlib import Path
    import json,base64
    Path('review/Placement.jpg').write_bytes(base64.b64decode(result['data']))
    Path('review/Placement.json').write_text(json.dumps(result['log'],indent=2)+'\n')
