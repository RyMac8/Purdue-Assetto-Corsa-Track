"""Switch the colour-blind options in one step. The game must be closed.
Usage: cb_switch.py install        make the option filters from the default filter (__Sol) and colourblind/options.ini
       cb_switch.py on <1-4>       turn option N on
       cb_switch.py next           the next option (after the last one: back to off)
       cb_switch.py off            back to the default filter
       cb_switch.py status         which filter is on
How it works: each option is a copy of the default filter with a different [COLOR] block, in the game's
system/cfg/ppfilters folder. Switching sets FILTER= under [POST_PROCESS] in the player's video.ini (backed up first)."""
import sys,os,re,shutil,subprocess,configparser,time,ctypes,ctypes.wintypes,uuid
ROOT=os.path.normpath(os.path.join(os.path.dirname(__file__),'..'))
AC=os.environ.get('AC_DIR',r'C:\Program Files (x86)\Steam\steamapps\common\assettocorsa')
PP=os.path.join(AC,'system','cfg','ppfilters');DEFAULT='__Sol'
def documents():
    """the player's Documents folder, wherever Windows keeps it (OneDrive or not)"""
    class G(ctypes.Structure): _fields_=[('a',ctypes.c_ulong),('b',ctypes.c_ushort),('c',ctypes.c_ushort),('d',ctypes.c_ubyte*8)]
    u=uuid.UUID('FDD39AD0-238F-46AF-ADB4-6C85480369C7').bytes_le;g=G.from_buffer_copy(u);p=ctypes.c_wchar_p()
    ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g),0,None,ctypes.byref(p));return p.value
VIDEO=os.path.join(documents(),'Assetto Corsa','cfg','video.ini');BK=os.path.join(ROOT,'backup','colourblind')
def options():
    c=configparser.ConfigParser();c.optionxform=str;c.read(os.path.join(ROOT,'colourblind','options.ini'));return c
def game_running():
    out=subprocess.run(['tasklist','/fi','imagename eq acs.exe'],capture_output=True,text=True).stdout
    return 'acs.exe' in out.lower()
def backup(path):
    os.makedirs(BK,exist_ok=True);d=os.path.join(BK,time.strftime('%Y%m%d_%H%M%S_')+str(time.time_ns()%10**6)+'_'+os.path.basename(path));shutil.copy2(path,d);return d
def current():
    m=re.search(r'^\[POST_PROCESS\][^\[]*?^FILTER=([^\r\n]*)',open(VIDEO,encoding='utf-8',errors='replace',newline='').read(),re.M);return m.group(1).strip() if m else None
def set_filter(name):
    if not os.path.exists(os.path.join(PP,name+'.ini')): sys.exit(f'no filter {name}.ini in the game: run "cb_switch.py install" first')
    t=open(VIDEO,encoding='utf-8',errors='replace',newline='').read()
    n,k=re.subn(r'(^\[POST_PROCESS\][^\[]*?^FILTER=)[^\r\n]*',lambda m:m.group(1)+name,t,count=1,flags=re.M)
    if not k: sys.exit('no FILTER= line under [POST_PROCESS] in video.ini: nothing changed')
    print('backup:',backup(VIDEO));open(VIDEO,'w',encoding='utf-8',newline='').write(n);print('filter now:',current())
def install():
    src=open(os.path.join(PP,DEFAULT+'.ini'),encoding='utf-8',errors='replace',newline='').read();c=options()
    for s in c.sections():
        o=c[s];nl='\r\n' if '\r\n' in src else '\n';blk=f"[COLOR]\nBRIGHTNESS={o['BRIGHTNESS']}\nCOLOR_TEMP=6500\nCONTRAST={o['CONTRAST']}\nHUE={o['HUE']}\nSATURATION={o['SATURATION']}\nSEPIA=0\nWHITE_BALANCE=6250\n"
        blk=blk.replace('\n',nl);t,k=re.subn(r'^\[COLOR\][^\[]*',lambda m:blk+nl,src,count=1,flags=re.M)
        if not k: sys.exit('the default filter has no [COLOR] block: nothing installed')
        t=f"; colour-blind option {s} ({o['NAME']}): a copy of {DEFAULT}.ini, only [COLOR] changed. Made by the West Lafayette track project."+nl+t
        d=os.path.join(PP,s+'.ini')
        if os.path.exists(d):
            if open(d,encoding='utf-8',errors='replace',newline='').read()==t: print('same:',s);continue
            print('backup:',backup(d))
        open(d,'w',encoding='utf-8',newline='').write(t);print('installed:',s,'-',o['NAME'])
if __name__=='__main__':
    a=sys.argv[1:] or ['status'];names=options().sections()
    if a[0]=='status':
        f=current();print('filter now:',f,'-',options()[f]['NAME'] if f in names else ('off (default)' if f==DEFAULT else 'not one of the options'));sys.exit()
    if game_running(): sys.exit('the game (acs.exe) is running: nothing changed. Close it first.')
    if a[0]=='install': install()
    elif a[0]=='off': set_filter(DEFAULT)
    elif a[0]=='on':
        if len(a)<2 or not a[1].isdigit() or not 1<=int(a[1])<=len(names): sys.exit(f'options are 1 to {len(names)}: nothing changed')
        set_filter(names[int(a[1])-1])
    elif a[0]=='next':
        f=current();i=names.index(f)+1 if f in names else 0;set_filter(names[i] if i<len(names) else DEFAULT)
    else: sys.exit(__doc__)
