import bpy,math
from mathutils import Vector
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,c,rough=.5):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m
def box(sz,loc,m,bev=.004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=sz
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;o.data.materials.append(m);return o
def loop(m,ang,r,w,tilt):
    cu=bpy.data.curves.new('l','CURVE');cu.dimensions='3D';cu.extrude=w/2;cu.bevel_depth=.0008
    s=cu.splines.new('BEZIER');s.bezier_points.add(2)
    for p in s.bezier_points: p.handle_left_type=p.handle_right_type='FREE'
    H=[((0,0,0),(-.01,0,0),(r*.6,0,-.005)),((r,0,r*.55),(r*1.05,0,r*.15),(r*.9,0,r*.95)),((0,0,.004),(r*.35,0,r*.7),(0,0,0))]
    for p,(q,a,b) in zip(s.bezier_points,H): p.tilt=math.pi/2;p.co=q;p.handle_left=a;p.handle_right=b
    o=bpy.data.objects.new('l',cu);bpy.context.collection.objects.link(o);o.data.materials.append(m)
    o.rotation_euler=(0,tilt,ang);return o
def gift(w,d,h,pap,rib,out,yaw=-14):
    reset();sc=bpy.context.scene
    root=bpy.data.objects.new('r',None);bpy.context.collection.objects.link(root);obs=[]
    obs.append(box((w,d,h),(0,0,h/2),mat('p',*pap)));R=mat('r',*rib);e=.0022
    obs.append(box((w*.13,d+2*e,h+2*e),(0,0,h/2),R,.001))
    obs.append(box((w+3.2*e,d+3.2*e,w*.13),(0,0,h*.55),R,.001))
    for k in range(7):
        o=loop(R,k*2*math.pi/7+.3,.040+.006*(k%2),.018,-.15);o.location=(0,0,h+.002);obs.append(o)
    for k in range(5):
        o=loop(R,k*2*math.pi/5+.8,.028,.016,-.75);o.location=(0,0,h+.006);obs.append(o)
    for o in obs:o.parent=root
    root.rotation_euler=(0,0,math.radians(yaw))
    cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(c);sc.camera=c
    c.location=(0,-2.2,-.12);t=Vector((0,0,.13));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
    cd.lens=36*2.2/.34
    def area(l,e,s,col):
        ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.size=s;ld.color=col
        o=bpy.data.objects.new('a',ld);o.location=l;o.rotation_euler=(Vector((0,0,.1))-o.location).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
    area((.6,-1.2,1.6),22,.5,(1,.80,.58));area((-1.5,-1.2,.6),10,1.5,(1,.86,.70))
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True
    bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,.82,.62,1);bg.inputs[1].default_value=.45
    sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=False;sc.render.film_transparent=True
    sc.render.resolution_x=sc.render.resolution_y=700;sc.view_settings.view_transform='Standard'
    sc.render.filepath=out;bpy.ops.render.render(write_still=True)
gift(.20,.14,.21,((.33,.008,.012),.4),((.80,.66,.45),.35),'planos/EN23/g_red.png')
gift(.15,.13,.13,((.015,.12,.055),.45),((.62,.36,.08),.3),'planos/EN23/g_green.png')
gift(.19,.14,.10,((.70,.55,.36),.6),((.45,.015,.02),.35),'planos/EN23/g_kraft.png')
