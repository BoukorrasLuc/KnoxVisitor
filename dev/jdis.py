"""Désassemble les méthodes d'une classe Java du jeu (projectzomboid.jar), sans décompilateur.

Sert à vérifier ce que fait vraiment une fonction appelée par le mod (exemple : IsoZombie.isRemoteZombie).
Usage : python3 -I dev/jdis.py <Classe.class> [méthode ...]
Extraire d'abord la classe : unzip projectzomboid.jar zombie/characters/IsoZombie.class
"""
import struct, sys
OPS = {0:'nop',1:'aconst_null',2:'iconst_m1',3:'iconst_0',4:'iconst_1',5:'iconst_2',6:'iconst_3',7:'iconst_4',8:'iconst_5',9:'lconst_0',10:'lconst_1',11:'fconst_0',12:'fconst_1',13:'fconst_2',14:'dconst_0',15:'dconst_1',16:'bipush',17:'sipush',18:'ldc',19:'ldc_w',20:'ldc2_w',21:'iload',22:'lload',23:'fload',24:'dload',25:'aload',
26:'iload_0',27:'iload_1',28:'iload_2',29:'iload_3',30:'lload_0',31:'lload_1',32:'lload_2',33:'lload_3',34:'fload_0',35:'fload_1',36:'fload_2',37:'fload_3',38:'dload_0',39:'dload_1',40:'dload_2',41:'dload_3',42:'aload_0',43:'aload_1',44:'aload_2',45:'aload_3',46:'iaload',47:'laload',48:'faload',49:'daload',50:'aaload',51:'baload',52:'caload',53:'saload',54:'istore',55:'lstore',56:'fstore',57:'dstore',58:'astore',
59:'istore_0',60:'istore_1',61:'istore_2',62:'istore_3',63:'lstore_0',64:'lstore_1',65:'lstore_2',66:'lstore_3',67:'fstore_0',68:'fstore_1',69:'fstore_2',70:'fstore_3',71:'dstore_0',72:'dstore_1',73:'dstore_2',74:'dstore_3',75:'astore_0',76:'astore_1',77:'astore_2',78:'astore_3',79:'iastore',80:'lastore',81:'fastore',82:'dastore',83:'aastore',84:'bastore',85:'castore',86:'sastore',87:'pop',88:'pop2',89:'dup',90:'dup_x1',91:'dup_x2',92:'dup2',93:'dup2_x1',94:'dup2_x2',95:'swap',
96:'iadd',97:'ladd',98:'fadd',99:'dadd',100:'isub',101:'lsub',102:'fsub',103:'dsub',104:'imul',105:'lmul',106:'fmul',107:'dmul',108:'idiv',109:'ldiv',110:'fdiv',111:'ddiv',112:'irem',113:'lrem',114:'frem',115:'drem',116:'ineg',117:'lneg',118:'fneg',119:'dneg',120:'ishl',121:'lshl',122:'ishr',123:'lshr',124:'iushr',125:'lushr',126:'iand',127:'land',128:'ior',129:'lor',130:'ixor',131:'lxor',132:'iinc',133:'i2l',134:'i2f',135:'i2d',136:'l2i',137:'l2f',138:'l2d',139:'f2i',140:'f2l',141:'f2d',142:'d2i',143:'d2l',144:'d2f',145:'i2b',146:'i2c',147:'i2s',148:'lcmp',149:'fcmpl',150:'fcmpg',151:'dcmpl',152:'dcmpg',
153:'ifeq',154:'ifne',155:'iflt',156:'ifge',157:'ifgt',158:'ifle',159:'if_icmpeq',160:'if_icmpne',161:'if_icmplt',162:'if_icmpge',163:'if_icmpgt',164:'if_icmple',165:'if_acmpeq',166:'if_acmpne',167:'goto',168:'jsr',169:'ret',170:'tableswitch',171:'lookupswitch',172:'ireturn',173:'lreturn',174:'freturn',175:'dreturn',176:'areturn',177:'return',178:'getstatic',179:'putstatic',180:'getfield',181:'putfield',182:'invokevirtual',183:'invokespecial',184:'invokestatic',185:'invokeinterface',186:'invokedynamic',187:'new',188:'newarray',189:'anewarray',190:'arraylength',191:'athrow',192:'checkcast',193:'instanceof',194:'monitorenter',195:'monitorexit',196:'wide',197:'multianewarray',198:'ifnull',199:'ifnonnull',200:'goto_w',201:'jsr_w'}
def parse(path):
    d = open(path, "rb").read(); p = 8
    n = struct.unpack(">H", d[p:p+2])[0]; p += 2
    cp = [None]*n; i = 1
    while i < n:
        t = d[p]
        if t == 1:
            l = struct.unpack(">H", d[p+1:p+3])[0]; cp[i] = ("utf8", d[p+3:p+3+l].decode("utf8","replace")); p += 3+l
        elif t == 3: cp[i] = ("int", struct.unpack(">i", d[p+1:p+5])[0]); p += 5
        elif t == 4: cp[i] = ("float", struct.unpack(">f", d[p+1:p+5])[0]); p += 5
        elif t == 5: cp[i] = ("long", struct.unpack(">q", d[p+1:p+9])[0]); p += 9; i += 1
        elif t == 6: cp[i] = ("double", struct.unpack(">d", d[p+1:p+9])[0]); p += 9; i += 1
        elif t in (7,8,16,19,20): cp[i] = (t, struct.unpack(">H", d[p+1:p+3])[0]); p += 3
        elif t in (9,10,11,12,17,18): cp[i] = (t, struct.unpack(">HH", d[p+1:p+5])); p += 5
        elif t == 15: cp[i] = (t, None); p += 4
        else: raise ValueError(t)
        i += 1
    def utf(k): return cp[k][1]
    def ref(k):
        t, v = cp[k]
        if t in (9,10,11):
            cls = utf(cp[v[0]][1]); nt = cp[v[1]][1]
            return f"{cls.split('/')[-1]}.{utf(nt[0])}{utf(nt[1]) if t != 9 else ''}"
        if t == 7: return utf(v)
        if t == 8: return repr(utf(v))
        if t in ("int","float","long","double"): return str(v)
        if t == 18: return f"indy#{utf(cp[v[1]][1][0])}"
        return str(cp[k])
    p += 6
    ni = struct.unpack(">H", d[p:p+2])[0]; p += 2 + 2*ni
    res = []
    for section in range(2):
        cnt = struct.unpack(">H", d[p:p+2])[0]; p += 2
        for _ in range(cnt):
            acc, nm, ds, ac = struct.unpack(">HHHH", d[p:p+8]); p += 8
            attrs = {}
            for _ in range(ac):
                an, al = struct.unpack(">HI", d[p:p+6]); attrs[utf(an)] = d[p+6:p+6+al]; p += 6+al
            if section == 1: res.append((utf(nm), utf(ds), attrs))
    return res, ref
def dis(code, ref):
    clen = struct.unpack(">I", code[4:8])[0]; c = code[8:8+clen]; i = 0; out = []
    while i < len(c):
        op = c[i]; nm = OPS.get(op, f"op{op}"); s = f"{i:5}: {nm}"
        if op in (16,): s += f" {struct.unpack('>b', c[i+1:i+2])[0]}"; i += 2
        elif op == 17: s += f" {struct.unpack('>h', c[i+1:i+3])[0]}"; i += 3
        elif op == 18: s += f" {ref(c[i+1])}"; i += 2
        elif op in (19,20): s += f" {ref(struct.unpack('>H', c[i+1:i+3])[0])}"; i += 3
        elif op in (21,22,23,24,25,54,55,56,57,58,169): s += f" {c[i+1]}"; i += 2
        elif op == 188: s += f" t{c[i+1]}"; i += 2
        elif op == 132: s += f" {c[i+1]} {struct.unpack('>b', c[i+2:i+3])[0]}"; i += 3
        elif 153 <= op <= 168 or op in (198,199): s += f" ->{i + struct.unpack('>h', c[i+1:i+3])[0]}"; i += 3
        elif op in (200,201): s += f" ->{i + struct.unpack('>i', c[i+1:i+5])[0]}"; i += 5
        elif op in (178,179,180,181,182,183,184,187,189,192,193): s += f" {ref(struct.unpack('>H', c[i+1:i+3])[0])}"; i += 3
        elif op in (185,186): s += f" {ref(struct.unpack('>H', c[i+1:i+3])[0])}"; i += 5
        elif op == 197: s += f" {ref(struct.unpack('>H', c[i+1:i+3])[0])}"; i += 4
        elif op == 196:
            if c[i+1] == 132: i += 6
            else: i += 4
        elif op == 170:
            j = (i+4) & ~3; df, lo, hi = struct.unpack(">iii", c[j:j+12]); s += f" [{lo}..{hi}] default->{i+df}"; i = j + 12 + 4*(hi-lo+1)
        elif op == 171:
            j = (i+4) & ~3; df, np_ = struct.unpack(">ii", c[j:j+8]); s += f" n={np_} default->{i+df}"; i = j + 8 + 8*np_
        else: i += 1
        out.append(s)
    return out
if __name__ == "__main__":
    methods, ref = parse(sys.argv[1]); want = sys.argv[2:]
    for name, desc, attrs in methods:
        if (not want or name in want) and "Code" in attrs:
            print("==", name, desc)
            for l in dis(attrs["Code"], ref): print(l)
