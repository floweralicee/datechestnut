"""FK fitting rig for the still. Build after the UV bind and painted edges."""
def armature():
    import numpy as np
    data=b.data.armatures.new('Mother • upper limbs')
    rig=obj('Mother • FK',data)
    bind(rig,body)
    rig.show_in_front=True
    data.display_type='STICK'
    arms=data.collections.new('Shoulders and wrists')
    fingers=data.collections.new('Finger curl')
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=rig
    rig.select_set(True)
    b.ops.object.mode_set(mode='EDIT')
    def chain(names,points,side,up=None):
        for j,(n,start,end) in enumerate(zip(names,points,points[1:])):
            bone=data.edit_bones.new(n+'.'+side)
            bone.head,bone.tail=start,end
            bone.parent=up
            bone.use_connect=j>0
            bone.align_roll(Vector((0,-1,0)))
            up=bone
        return up
    for side in joints:
        wrist=chain(['UpperArm','Forearm','Hand'],joints[side],side)
        for name,path in digits[side].items():
            chain([name+str(i) for i in (1,2,3)],path,side,wrist)
    b.ops.object.mode_set(mode='OBJECT')
    for bone in data.bones:
        major=bone.name.startswith(('UpperArm','Forearm','Hand'))
        (arms if major else fingers).assign(bone)
        bone.color.palette='THEME04' if bone.name.endswith('.R') else 'THEME03'
        pb=rig.pose.bones[bone.name]
        pb.rotation_mode='XYZ'
        pb.lock_location=pb.lock_scale=(True,True,True)
    b.context.view_layer.update()
    def assign(ob,n,w):
        vg=ob.vertex_groups.new(name=n)
        if isinstance(w,int):
            vg.add(list(range(len(ob.data.vertices))),w,'REPLACE')
            return
        for i in np.flatnonzero(w>.0001):
            vg.add([int(i)],float(w[i]),'REPLACE')
    def skinning(ob):
        mod=ob.modifiers.new('Mother • joint weights','ARMATURE')
        mod.object=rig
        mod.use_deform_preserve_volume=True
        ob.modifiers.move(len(ob.modifiers)-1,0)
    for side,hand,sleeve,cuff in [('R',right_hand,'Far sleeve','Right cuff'),('L',left_hand,'Near sleeve','Turned cuff')]:
        suf='.'+side
        # Match digit segments in the bent rest pose. A broad palm anchors the webs.
        pos=np.array([tuple(hand.matrix_world@v.co) for v in hand.data.vertices])
        bones=[bone for bone in data.bones if bone.name.endswith(suf) and not bone.name.startswith('UpperArm')]
        ds=[]
        for bone in bones:
            start,end=np.array(bone.head_local),np.array(bone.tail_local)
            delta=end-start
            rel=pos-start
            u=np.clip((rel@delta)/(delta@delta),0,1)
            dist=np.linalg.norm(rel-u[:,None]*delta,axis=1)
            if bone.name.startswith('Hand'):dist-=2.6
            if bone.name.startswith('Forearm'):dist-=1.5
            ds.append(dist)
        ds=np.stack(ds)
        w=np.maximum(0,1-(ds-ds.min(axis=0))/5.5)**2
        w/=w.sum(axis=0)
        for bone,weight in zip(bones,w):assign(hand,bone.name,weight)
        skinning(hand)
        for ob in list(s.objects):
            if ob.type!='MESH':continue
            source=ob.parent if ob.name.startswith(('Dab |','Bristle |')) else ob
            if source==hand and ob!=hand:
                # Transfer weights from the grip to each dry stroke on the knuckles.
                from mathutils.kdtree import KDTree
                tree=KDTree(len(pos))
                for index,point in enumerate(pos):tree.insert(point,index)
                tree.balance()
                ids=[tree.find(ob.matrix_world@p.co)[1] for p in ob.data.vertices]
                for bone,weight in zip(bones,w):assign(ob,bone.name,weight[ids])
            elif source.name.startswith(sleeve):
                if ob==source:
                    j=np.arange(len(ob.data.vertices))//16
                    mid=4.9 if side=='R' else 5.9
                    a=np.clip((j-mid+2)/4,0,1)
                    a=a*a*(3-2*a)
                else:a=np.ones(len(ob.data.vertices))
                assign(ob,'UpperArm'+suf,1-a)
                assign(ob,'Forearm'+suf,a)
            elif source.name.startswith(cuff):assign(ob,'Forearm'+suf,1)
            elif side=='R' and source.name.startswith('Stirring paddle'):assign(ob,'Hand.R',1)
            else:continue
            skinning(ob)
    return rig
actors.append(group('06b  |   Mother • pose rig'))
fk=armature()
