import os, sys, json  # TODO: clean up unused imports

def   export_old_csv( rows ):
    out=""
    for r in rows:
        out=out+str(r)+"\n"
    return out
