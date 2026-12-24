import bpy, math, random, sys, os
OUT=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
V=0.105
# colours: base -> three shades
PAL={"navy":(0x1c,0x2a,0x66),"navy2":(0x14,0x1c,0x44),"gold":(0xff,0xb8,0x1c),"gold2":(0xe0,0x8a,0x10),"blue":(0x1f,0x6b,0xf0),"white":(0xf4,0xf6,0xfc),
"wood":(0xff,0xc4,0x5c),"wood2":(0xe8,0x9a,0x34),"red":(0xe0,0x2c,0x40),"dark":(0x4a,0x2a,0x18)}
N=8; C=16
names=list(PAL); cell={}
px=[0.0]*(N*C*N*C*4)
def put(i,rgb):
    cx,cy=i%N,i//N
    for y in range(C):
        for x in range(C):
            e=min(x,y,C-1-x,C-1-y); f=0.80 if e==0 else (0.92 if e==1 else (1.05 if (x+C-y)>C+4 and e==2 else 1.0))
            o=((cy*C+y)*N*C+cx*C+x)*4
            for k in range(3): px[o+k]=min(rgb[k]/255*f,1)
            px[o+3]=1
i=0
for n in names:
    for s in range(3):
        f=(1.0,0.92,1.08)[s]; put(i,[min(255,c*f) for c in PAL[n]]); cell[(n,s)]=i; i+=1
img=bpy.data.images.new("BatPixels",N*C,N*C); img.pixels=px; img.filepath_raw=OUT+"/BatPixels.png"; img.file_format="PNG"; img.save(); img.pack()
mat=bpy.data.materials.new("Pixels"); mat.use_nodes=True
b=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); t=mat.node_tree.nodes.new("ShaderNodeTexImage"); t.image=img; t.interpolation="Closest"; mat.node_tree.links.new(t.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.7
def glow(name,rgb):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); c=[(v/255)**2.2 for v in rgb]+[1]
    b.inputs["Base Color"].default_value=c; b.inputs["Emission Color"].default_value=c; b.inputs["Emission Strength"].default_value=1.2; return m
G={"bolt":glow("Bolt",(255,214,40)),"flame1":glow("Flame1",(255,96,16)),"flame2":glow("Flame2",(255,190,30)),"flame3":glow("Flame3",(255,244,150))}
DIRS=[((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)]),((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)])]
def mesh(name,vox,solid,material,tex):
    vs=[];fs=[];uv=[];ix={}
    for (x,y,z),col in sorted(vox.items()):
        for d,q in DIRS:
            if (x+d[0],y+d[1],z+d[2]) in solid: continue
            f=[]
            for c in q:
                p=(x+c[0],y+c[1],z+c[2])
                if p not in ix: ix[p]=len(vs); vs.append(((p[0])*V,(p[1])*V,p[2]*V))
                f.append(ix[p])
            fs.append(f)
            if tex:
                i=cell[col]; u,w=i%N,i//N; e=.02
                uv+=[((u+e)/N,(w+e)/N),((u+1-e)/N,(w+e)/N),((u+1-e)/N,(w+1-e)/N),((u+e)/N,(w+1-e)/N)]
            else: uv+=[(0,0)]*4
    m=bpy.data.meshes.new(name); m.from_pydata(vs,[],fs); l=m.uv_layers.new(name="UVMap")
    for k,p in enumerate(uv): l.data[k].uv=p
    m.materials.append(material); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    print(name,"tris",len(fs)*2); return o
BOLT="""...###
...###
..###.
..###.
.###..
.###..
######
######
...##.
...##.
..##..
..##..
.##...
.##...
.#....
#.....""".split("\n")
L=64
def radius(z):
    if z<2: return 4.0
    if z<3: return 3.4
    if z<21: return 2.55
    if z<39: 
        k=(z-21)/18; k=k*k*(3-2*k); return 2.55+k*2.9
    if z<61: return 5.5
    return [5.1,4.3,3.2][z-61]
def bat(name,style,X):
    rnd=random.Random(3); vox={}; bolt={}; fl=[{},{},{}]
    def sh(n): return (n,rnd.choice((0,0,1,2)))
    for z in range(L):
        r=radius(z)
        for x in range(-9,9):
            for y in range(-9,9):
                d=math.hypot(x+.5,y+.5)
                if d>r+.05: continue
                a=math.atan2(y+.5,x+.5)/(2*math.pi)
                if style=="post":
                    if z<3: c="gold"
                    elif z<21: c="white" if (z+int(a*6+6))%6<2 else "blue"
                    elif z<24: c="gold"
                    elif z<61: c="navy2" if (x*3+y*5+z//3)%11==0 else "navy"
                    else: c="gold"
                else:
                    if z<3: c="red"
                    elif z<21: c="white" if (z+int(a*6+6))%6<2 else "navy"
                    elif z<24: c="red"
                    elif z<61: c="wood2" if ((x*2+y*3)%7==0 or rnd.random()<.05) else "wood"
                    else: c="dark" if (d<2.6) else "wood2"
                vox[(x,y,z)]=sh(c)
    def ring(z0,z1,r,c):
        for z in range(z0,z1):
            for x in range(-9,9):
                for y in range(-9,9):
                    if math.hypot(x+.5,y+.5)<=r+.05: vox[(x,y,z)]=sh(c)
    m="gold" if style=="post" else "red"
    ring(21,23,4.1,m); ring(38,40,6.4,m); ring(57,59,6.4,m)
    for k in range(8):   # studs on the rings
        a=k/8*2*math.pi+.39
        for z in (38,57): 
            for dz in (0,1): vox[(math.floor(math.cos(a)*6.6),math.floor(math.sin(a)*6.6),z+dz)]=sh("white")
    for s in (-1,1):     # the bolt: raised, on the front and the back
        for j,row in enumerate(BOLT):
            for i,ch in enumerate(row):
                if ch!="#": continue
                x=(i-3)*s if s>0 else -(i-3)-1; z=56-j
                y=max(yy for (xx,yy,zz) in vox if xx==x and zz==z) if s>0 else min(yy for (xx,yy,zz) in vox if xx==x and zz==z)
                for e in range(-1,2):
                    if (x,y+s,z) not in vox: bolt[(x,y+s,z)]=1
        # dark edge round it
        for (x,y,z) in [k for k in bolt if (k[1]>0)==(s>0)]:
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                q=(x+dx,y-s,z+dz)
                if q in vox and (x+dx,y,z+dz) not in bolt: vox[q]=("navy2",0) if style=="post" else ("red",0)
    if style=="fire":
        T=[(0,17),(.7,24),(1.35,15),(2.0,27),(2.75,18),(3.4,25),(4.1,16),(4.75,26),(5.5,20)]
        for z in range(46,L+18):
            for x in range(-10,10):
                for y in range(-10,10):
                    if (x,y,z) in vox or (x,y,z) in bolt: continue
                    d=math.hypot(x+.5,y+.5); a=math.atan2(y+.5,x+.5)%(2*math.pi)
                    for ta,h in T:
                        da=abs((a-ta+math.pi)%(2*math.pi)-math.pi); k=(z-46-(h%3)*2)/h
                        if k<0 or k>1: continue
                        lean=6.3+ (1.2*math.sin(k*3)) - max(0,(z-L+2))*.28
                        w=.42*(1-k)**.7
                        if da<w and abs(d-lean)<.9 and not(da<.0): fl[1 if da<w*.45 and k<.7 else 0][(x,y,z)]=1
                    if z>=L-1:
                        k=min((z-L+1)/15,1)
                        if d<4.2*(1-k)**.8+.35*math.sin(z*1.3+a*2): fl[2 if d<2.2*(1-k)-.3 or k<.2 else 1][(x,y,z)]=1
        for z in range(0,0): pass
    for q in fl:
        for k in list(q):
            if k in vox: del q[k]
    seen=set()
    for q in reversed(fl):
        for k in list(q):
            if k in seen: del q[k]
            seen.add(k)
    objs=[mesh(name+"_Body",vox,vox,mat,True),mesh(name+"_Bolt",bolt,bolt,G["bolt"],False)]
    if style=="fire":
        for i in range(3): objs.append(mesh(f"{name}_Flame{i+1}",fl[i],fl[i],G[f"flame{i+1}"],False))
    return objs
A=bat("PostBat","post",0); B=bat("FireBat","fire",0)
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.export_scene.gltf(filepath=OUT+"/FusionBats.glb",export_format="GLB",use_selection=False,export_apply=True)
for o in A: o.location.x=-1.3
for o in B: o.location.x=1.3
sc=bpy.context.scene
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=="BACKGROUND").inputs[0].default_value=(.35,.55,.85,1)
s=bpy.data.objects.new("S",bpy.data.lights.new("S","SUN")); s.data.energy=3; s.rotation_euler=(.8,.2,-.5); sc.collection.objects.link(s)
c=bpy.data.objects.new("C",bpy.data.cameras.new("C")); sc.collection.objects.link(c); c.data.type="ORTHO"; c.data.ortho_scale=9.6; c.location=(4,-12,8.2); from mathutils import Vector
c.rotation_euler=(Vector((0,0,4.1))-c.location).to_track_quat("-Z","Y").to_euler(); sc.camera=c
sc.render.engine="CYCLES"; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.render.resolution_x=900; sc.render.resolution_y=900; sc.view_settings.view_transform="Standard"; sc.render.filepath=OUT+"/preview.png"; bpy.ops.render.render(write_still=True)
