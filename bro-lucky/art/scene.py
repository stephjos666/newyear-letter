# ภาพชุด Bro.Lucky เช้าวันปีใหม่ เดซี่ ทานตะวัน โคลเวอร์ เรนเดอร์ด้วย Blender (bpy)  : python art/scene.py <ชั้นภาพ> <ไฟล์> <กว้าง> <สูง> <samples>
import bpy, sys, math, random
from mathutils import Vector, noise
what, out, RW, RH, SP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; random.seed(7)
def add(name, data): o = bpy.data.objects.new(name, data); C.objects.link(o); return o
def srgb(h): v = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in v) + (1,)
def mat(name, col, rough=.8, sheen=0, sss=0, spec=.3, coat=0, bump=None, vary=None, trans=0, ging=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(col); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.05, .02, .01); b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .18
    tc = N.new('ShaderNodeTexCoord')
    if vary:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = vary[1]; n.inputs['Detail'].default_value = 6; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = srgb(vary[0]); r.color_ramp.elements[1].color = srgb(col); L.new(tc.outputs['Object'], n.inputs['Vector']); L.new(n.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    if bump == 'paper':
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .68; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .22; u.inputs['Distance'].default_value = .006; L.new(tc.outputs['Object'], n.inputs['Vector']); L.new(n.outputs['Fac'], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    if bump == 'linen': # ด้ายพุ่งด้ายยืน
        hs = []; ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 7; mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = (.03, .03, 0); L.new(tc.outputs['Object'], ns.inputs['Vector']); L.new(ns.outputs['Color'], mx.inputs[0]); L.new(tc.outputs['Object'], mx.inputs[2])
        for d in 'XY': w = N.new('ShaderNodeTexWave'); w.bands_direction = d; w.inputs['Scale'].default_value = 27; w.inputs['Distortion'].default_value = 1.2; w.inputs['Detail Scale'].default_value = 3; L.new(mx.outputs[0], w.inputs['Vector']); hs.append(w)
        a = N.new('ShaderNodeMath'); a.operation = 'MAXIMUM'; L.new(hs[0].outputs['Fac'], a.inputs[0]); L.new(hs[1].outputs['Fac'], a.inputs[1]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .55; u.inputs['Distance'].default_value = .012; L.new(a.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
        r2 = N.new('ShaderNodeMix'); r2.data_type = 'RGBA'; r2.blend_type = 'MULTIPLY'; r2.inputs[0].default_value = .16; src = b.inputs['Base Color'].links[0].from_socket
        if ging: # ลายตารางทอ
            sp = N.new('ShaderNodeSeparateXYZ'); L.new(mx.outputs[0], sp.inputs[0]); st = []
            for ax in 'X': md = N.new('ShaderNodeMath'); md.operation = 'PINGPONG'; md.inputs[1].default_value = .15; L.new(sp.outputs[ax], md.inputs[0]); gt = N.new('ShaderNodeMapRange'); gt.inputs[1].default_value = .073; gt.inputs[2].default_value = .077; L.new(md.outputs[0], gt.inputs[0]); st.append(gt)
            hf = st[0]; gx = N.new('ShaderNodeMix'); gx.data_type = 'RGBA'; gx.inputs[7].default_value = srgb(ging); L.new(hf.outputs[0], gx.inputs[0]); L.new(src, gx.inputs[6]); src = gx.outputs[2]
        L.new(src, r2.inputs[6]); L.new(a.outputs[0], r2.inputs[7]); L.new(r2.outputs[2], b.inputs['Base Color'])
    if bump == 'petal': n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 5; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .35; u.inputs['Distance'].default_value = .02; L.new(n.outputs['Fac'], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    if trans: b.inputs['Transmission Weight'].default_value = 0; 
    return m
def mesh(name, vs, fs, m, smooth=True, sub=0, solid=0):
    d = bpy.data.meshes.new(name); d.from_pydata(vs, [], fs); d.update(); d.materials.append(m)
    if smooth:
        for p in d.polygons: p.use_smooth = True
    o = add(name, d)
    if solid: k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = solid; k.offset = 0
    if sub: k = o.modifiers.new('s', 'SUBSURF'); k.levels = k.render_levels = sub
    return o
def grid(name, w, h, nx, ny, f, m, **k): # f(u,v)->Vector
    vs = [f(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; fs = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; return mesh(name, vs, fs, m, **k)
def tube(pts, r, m, taper=1.):
    c = bpy.data.curves.new('stem', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = 1 - (1 - taper) * i / (len(pts) - 1)
    c.materials.append(m); return add('stem', c)

# ---------- ดอกไม้ ----------
def rose(at, R, col, deep, tilt, seed):
    rr = random.Random(seed); m = mat('rose' + str(seed), col, .62, .5, .12, .25, bump='petal', vary=(deep, 3)); root = add('rose', None); n = 30
    for k in range(n):
        q = k / (n - 1); a0 = k * 2.399963 + rr.uniform(-.2, .2); rad = R * (.05 + .62 * q ** 1.15); wd = R * (.26 + .62 * q); ht = R * (.62 + .12 * math.sin(q * 3)) * rr.uniform(.92, 1.08); lean = -.12 + 1.25 * q ** 1.9; curl = .1 + .75 * q; ph = rr.uniform(0, 6)
        def f(u, v):
            s = (u - .5) * 2; ed = (1 - abs(s) ** 2.6 * .55 * v); vv = v * ed; an = a0 + s * wd / (rad + R * .22) * (.55 + .45 * math.sin(min(1, v * 1.3) * math.pi / 2)); th = lean * vv; out_ = rad * (.35 + .65 * min(1, vv * 2)) + ht * vv * math.sin(th) * .9; z = ht * vv * math.cos(th * .85)
            if vv > .72: e = (vv - .72) / .28; out_ += R * .2 * curl * e * e; z -= R * .16 * curl * e * e
            wv = R * .022 * math.sin(s * 5 + ph) * v; return Vector((math.cos(an) * (out_ + wv), math.sin(an) * (out_ + wv), z + wv))
        o = grid('petal', 1, 1, 14, 12, f, m, solid=R * .012, sub=1); o.parent = root
    g = mat('sepal' + str(seed), '#5d6b46', .7)
    root.location = at; root.rotation_euler = tilt; return root
def sprig(at, ang, L, seed): # ดอกยิปโซ
    rr = random.Random(seed); st = bpy.data.materials.get('gst') or mat('gst', '#7d8460', .7); w = bpy.data.materials.get('gyp') or mat('gyp', '#fff9f0', .7, .3, .2)
    if 'bl' not in bpy.data.meshes:
        vs, fs = [], []
        for ring, (cnt, rad, up) in enumerate([(6, .046, .012), (5, .032, .026), (4, .018, .036)]):
            for i in range(cnt):
                a = i / cnt * 6.283 + ring * .5; d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)); b = len(vs); up2 = Vector((0, 0, 1)); vs += [Vector((0, 0, .008 + ring * .004)), d * rad * .55 + t * rad * .42 + up2 * up, d * rad + t * rad * .2 + up2 * up * 1.3, d * rad * .92 + up2 * up * 1.1, d * rad - t * rad * .2 + up2 * up * 1.3, d * rad * .55 - t * rad * .42 + up2 * up]; fs += [(b, b+1, b+2, b+3), (b, b+3, b+4, b+5)]
        d = bpy.data.meshes.new('bl'); d.from_pydata(vs, [], fs); d.materials.append(w)
    def flower(p, s, dr): o = add('fl', bpy.data.meshes['bl']); o.location = p; o.scale = (s, s, s); o.rotation_euler = (rr.uniform(-.9, .9), rr.uniform(-.9, .9), rr.uniform(0, 6))
    def branch(p, a, l, r, dep):
        pts = [Vector(p)]; aa = a; n = 5
        for i in range(n): aa += rr.uniform(-.13, .13); q = pts[-1] + Vector((math.cos(aa), math.sin(aa), 0)) * l / n; q.z = max(.025, min(.32, q.z + rr.uniform(-.02, .05))); pts.append(q)
        tube(pts, r, st, .55)
        if dep == 0: flower(pts[-1], rr.uniform(.8, 1.35), aa); return
        for i in range(1, n + 1):
            for sg in ((-1, 1) if i > 1 else (rr.choice((-1, 1)),)):
                if rr.random() < .82: branch(pts[i], aa + sg * rr.uniform(.35, .8), l * rr.uniform(.28, .45), r * .6, dep - 1)
    branch(at, ang, L, .0085, 2)
def leafy(at, ang, L, seed): # ใบยูคาลิปตัส
    rr = random.Random(seed); m = bpy.data.materials.get('euc') or mat('euc', '#6fa868', .6, .3, .05, .3, vary=('#4f8d52', 4)); pts = [Vector(at)]; a = ang
    for i in range(9): a += rr.uniform(-.05, .12); pts.append(pts[-1] + Vector((math.cos(a) * L / 9, math.sin(a) * L / 9, .012 if i < 5 else -.004)))
    tube(pts, .011, mat('es', '#8a6a55', .6), .4)
    for i in range(1, 10):
        for sg in (-1, 1):
            z = (.19 - .012 * i) * rr.uniform(.85, 1.1); al = ang + sg * rr.uniform(.8, 1.2) + (a - ang) * i / 9; p = pts[i]; bd = rr.uniform(.05, .22)
            def f(u, v): s = (u - .5) * 2; w = z * .5 * math.sin(math.pi * min(1, v * .96 + .02)) ** .6; x, y = v * z * 1.15, s * w; return p + Vector((math.cos(al) * x - math.sin(al) * y, math.sin(al) * x + math.cos(al) * y, .02 + bd * v * z * 1.6 - abs(s) * -.02 + .03 * v))
            grid('lf', 1, 1, 6, 8, f, m, solid=.004, sub=1)

def vcol(name, rough=.6, sss=.08): # สีจากจุดบนใบ
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, '#ffffff', rough, .25, sss, .3, bump='petal'); N, L = m.node_tree.nodes, m.node_tree.links; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; L.new(a.outputs['Color'], N['Principled BSDF'].inputs['Base Color']); return m
def paint(o, cols): d = o.data; c = d.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); [setattr(c.data[i], 'color', v) for i, v in enumerate(cols)]
def mixc(a, b, t): t = max(0, min(1, t)); a, b = srgb(a), srgb(b); return tuple(x + (y - x) * t for x, y in zip(a, b))
def bloom(at, R, tilt, seed, kind): # เดซี่หรือทานตะวัน
    rr = random.Random(seed); root = add('bloom', None); sun = kind == 'sun'; m = vcol('pet' + kind, .62); cr = R * (.4 if sun else .25)
    for ly, (cnt, ln, up) in enumerate([(21, 1, .05), (19, .9, .17)] if sun else [(19, 1, .03), (17, .93, .11)]):
        for k in range(cnt):
            a0 = (k + ly * .5) / cnt * 6.28318 + rr.uniform(-.06, .06); l = (R * ln - cr * .7) * rr.uniform(.9, 1.06); w = R * (.155 if sun else .125) * rr.uniform(.9, 1.12); bend = rr.uniform(-.14, .1); tw_ = rr.uniform(-.25, .25); lift = up + rr.uniform(-.03, .05)
            def f(u, v):
                s = (u - .5) * 2; prof = (math.sin(math.pi * min(1, .1 + .9 * v)) ** .62 if sun else (.5 + .5 * v) * (1 - max(0, (v - .8) / .2) ** 2.4 * .82)); y = s * w * max(.02, prof); x = cr * .7 + l * v; z = R * (lift + .16 * math.sin(v * 2.2) + bend * v * v) - abs(s) ** 1.6 * w * .3 * (1 - v * .4) + tw_ * y * v + (.012 * R * math.cos(s * 9) if v > .1 else 0); return Vector((math.cos(a0) * x - math.sin(a0) * y, math.sin(a0) * x + math.cos(a0) * y, z))
            o = grid('pt', 1, 1, 8, 12, f, m, solid=R * .01, sub=1); o.parent = root; paint(o, [mixc('#f09a12' if sun else '#f4efcf', '#ffcb2e' if sun else '#ffffff', j / 12 * 1.7) for j in range(13) for i in range(9)])
    c = mat('ctr' + str(seed), '#5b3417' if sun else '#f7b51c', .8, .2, vary=('#3a2010' if sun else '#e08a10', 9)); c2 = mat('ct2' + str(seed), '#8a5424' if sun else '#ffc93a', .75)
    def dome(u, v): a = u * 6.28318; r = cr * math.sin(v * 1.57); return Vector((math.cos(a) * r, math.sin(a) * r, R * .1 + cr * .42 * math.cos(v * 1.57) ** .8 - (cr * .16 * math.exp(-(v / .3) ** 2) if sun else 0)))
    o = grid('dm', 1, 1, 40, 14, dome, c); o.parent = root; n = 300 if sun else 150
    if 'sd' not in bpy.data.meshes:
        bm = bpy.data.meshes.new('sd'); vs = [(0, 0, 1)] + [(math.cos(i * 1.0472) * .8, math.sin(i * 1.0472) * .8, .2) for i in range(6)]; bm.from_pydata(vs, [], [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)]); bm.materials.append(None)
    for k in range(n):
        q = ((k + .5) / n) ** .5; a = k * 2.399963; v = math.asin(min(1, q)) / 1.57; p = dome(a / 6.28318, v); z = cr * (.062 if sun else .082); e = add('se', bpy.data.meshes['sd']); e.location = p; e.scale = (z, z, z * 1.3); e.rotation_euler = (0, v * .8, a); e.parent = root; e.material_slots[0].link = 'OBJECT'; e.material_slots[0].material = c2 if (q > .62 or not sun) else c
    root.location = at; root.rotation_euler = tilt; return root
def clover(at, R, tilt, seed, stem=None): # โคลเวอร์สี่แฉก
    rr = random.Random(seed); root = add('clv', None); m = vcol('clover', .55, .05); base = rr.uniform(0, 1.5)
    for k in range(4):
        a0 = base + k * 1.5708 + rr.uniform(-.06, .06); up = rr.uniform(.1, .24); sz = R * rr.uniform(.93, 1.05); cols = []
        def f(u, v):
            s = (u - .5) * 2; w = sz * .47 * math.sin(math.pi * min(1, v * .78 + .0)) ** .85 if v < .64 else sz * .47 * (1 - ((v - .64) / .36) ** 2.6 * .42); ln = sz * (1 - .3 * math.exp(-(s / .3) ** 2) * v ** 3 - .2 * abs(s) ** 3.2 * v); x, y = .03 * R + ln * v, s * w; z = up * x + .2 * abs(y) + .02 * sz * math.sin(v * 7 + s * 4); return Vector((math.cos(a0) * x - math.sin(a0) * y, math.sin(a0) * x + math.cos(a0) * y, z))
        o = grid('cl', 1, 1, 14, 14, f, m, solid=R * .014, sub=1); o.parent = root
        for j in range(15):
            for i in range(15): s = abs(i / 7 - 1); v = j / 14; b = math.exp(-((v - .56 + .2 * s) / .07) ** 2) * .62; cols.append(mixc('#2f8a3e' if s > .07 else '#4fa552', '#cfe8b0', b))
        paint(o, cols)
    root.location = at; root.rotation_euler = tilt
    if stem: p = Vector(at); q = Vector(stem); tube([p, p.lerp(q, .5) + Vector((.05, .03, -.02)), q], .011, bpy.data.materials.get('cst') or mat('cst', '#5f9a4c', .6), .9)
    return root

def wood(): return bpy.data.materials.get('wood') or mat('wood', '#8f5a30', .38, 0, .03, .4, .35, vary=('#6b3f1f', 7))
def cross(at, L, ang, lean=0): # กางเขนไม้
    root = add('crs', None); m = wood(); w = L * .15
    for (cx, cy, sx, sy) in [(0, 0, w, L), (0, L * .17, L * .62, w * .98)]:
        x, y = sx / 2, sy / 2; z = L * .05; o = mesh('cb', [(cx + a * x, cy + b * y, c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, smooth=False); k = o.modifiers.new('b', 'BEVEL'); k.width = w * .16; k.segments = 4; o.parent = root
    root.location = at; root.rotation_euler = (lean, 0, ang); return root
def rosary(c, R, a0, seed, L=.3): # สายประคำ 5 ทศ วางเป็นวง ปลายสายเป็นกางเขน
    rr = random.Random(seed); m = wood(); cord = mat('cord', '#4a3423', .8); d = Vector((math.cos(a0), math.sin(a0), 0)); c = Vector(c)
    if 'bd' not in bpy.data.meshes:
        vs, fs = [], []
        for j in range(13):
            for i in range(20): t, q = j / 12 * math.pi, i / 20 * 6.28318; k = math.sin(t) * .999 + .12; vs.append((math.cos(q) * k, math.sin(q) * k, math.cos(t) * .95))
        fs = [(j*20+i, j*20+(i+1)%20, (j+1)*20+(i+1)%20, (j+1)*20+i) for j in range(12) for i in range(20)]; b = bpy.data.meshes.new('bd'); b.from_pydata(vs, [], fs); [setattr(q, 'use_smooth', True) for q in b.polygons]; b.materials.append(m)
    def bead(p, z, di): o = add('bead', bpy.data.meshes['bd']); o.location = p; o.scale = (z, z, z); o.rotation_euler = Vector(di).to_track_quat('Z', 'Y').to_euler()
    def at(t): a = a0 + t * 6.28318; q = R * (1 + .07 * math.sin(2 * a + 1) + .045 * math.sin(3 * a + .4)); return c + Vector((math.cos(a) * q * 1.08, math.sin(a) * q * .94, 0))
    seq = []; [seq.extend([1] * 10 + ([2] if k < 4 else [])) for k in range(5)]; tot = sum(1 if x == 1 else 2.3 for x in seq) + 2.4; t = 1.2
    for x in seq: w = 1 if x == 1 else 2.3; f = (t + w / 2) / tot; z = R * 2.95 / tot * (1 if x == 1 else 1.38); p = at(f); bead(p + Vector((0, 0, z)), z, at(f + .004) - at(f - .004)); t += w
    tube([at(i / 90) + Vector((0, 0, .022)) for i in range(91)], .0055, cord)
    st = at(0); n = d.cross(Vector((0, 0, 1))); pt = lambda u: st + d * u + n * .05 * math.sin(u * 7) + Vector((0, 0, .024)); g = R * .072
    tube([pt(i * g * 1.05) for i in range(13)], .0055, cord); bead(pt(0), g * .62, d)
    for u, z in [(2, .62), (3.7, .45), (4.8, .45), (5.9, .45), (7.6, .62)]: bead(pt(u * g), g * z, pt(u * g + .01) - pt(u * g - .01))
    e = pt(9.6 * g); ang = a0 + 1.5708 + .12; cross(e + d * L * .46 + Vector((0, 0, .004)), L, ang)

# ---------- แสงหน้าต่างผ่านใบไม้ ----------
def lights(gobo=True):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .84, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 4.3; s.angle = .05; s.color = (1, .9, .76); o = add('sun', s); d = Vector((-.95, .75, 1.05)).normalized(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if gobo:
        rr = random.Random(5); m = mat('g', '#000000'); 
        for i in range(70):
            a = rr.uniform(0, 6.28); t = rr.random(); cx, cy = rr.choice([(-1.7, 2.1), (.4, 2.5), (1.6, .3), (-1.9, -1.4), (1.7, -2.2)]); p = Vector((cx + rr.gauss(0, .55), cy + rr.gauss(0, .55), 0)) + d * rr.uniform(5, 7); z = rr.uniform(.18, .42); e, f2 = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); g = mesh('gb', [p, p + e * z + f2 * z * .3, p + e * z * 2.1, p + e * z - f2 * z * .3], [(0, 1, 2, 3)], m); g.visible_camera = False
def cam(w, h, x=0, y=0):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = add('c', c); o.location = (x, y, 9); S.camera = o
EW, EH, TIP = 2.12, 1.62, .9  # ซอง และระยะยอดฝาซอง
def paper(): return mat('env', '#ffd257', .86, .1, bump='paper', vary=('#ffcb48', 2.2))
def flat(name, P, m, z=0, bev=.012): # แผ่นกระดาษ ขอบหนานิดหน่อย
    d = bpy.data.meshes.new(name); n = len(P); d.from_pydata([(x, y, z) for x, y in P], [], [tuple(range(n))]); d.materials.append(m); o = add(name, d); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .009; k.offset = 1; b = o.modifiers.new('b', 'BEVEL'); b.width = .004; b.segments = 2; return o
def rounded(P, r=.05, n=6):
    out_ = []; N = len(P)
    for i in range(N):
        a, b, c = Vector(P[i-1]), Vector(P[i]), Vector(P[(i+1) % N]); u, v = (a - b).normalized(), (c - b).normalized(); p, q = b + u * r, b + v * r
        for k in range(n + 1): t = k / n; out_.append(tuple(p * (1-t)**2 + b * 2*t*(1-t) + q * t*t))
    return out_
w2, h2 = EW / 2, EH / 2
if what in ('tall', 'wide', 'plain'):
    import numpy as np
    cl = mat('linen', '#fbfdff', .94, .2, spec=.1, bump='linen', vary=('#eef5fb', 1.6), ging='#9ccbec'); LX, LY = (3.4, 5.4) if what == 'tall' else (6.6, 6.6) if what == 'plain' else (6.6, 4.4)
    def f(u, v): x, y = (u - .5) * LX, (v - .5) * LY; p = Vector((x * .55 + 3, y * .4 + x * .22, 1)); z = .16 * noise.fractal(p, .9, 2.1, 3); z += .055 * abs(noise.noise(Vector((x * 1.1 + y * .8, (y - x * .6) * .35, 4)))) ; return Vector((x, y, z * .75 - .09))
    grid('cloth', 1, 1, 260, 260, f, cl, sub=1)
    if what == 'plain': cam(4.4, 4.4)
    elif what == 'tall':
        cam(2.4, 4.8 if RH / RW >= 2 else 2.4 * RH / RW)
        leafy((-1.32, 1.3, .05), 1.0, 1.4, 3); sprig((-1.45, 1.55, .06), .2, 1.7, 11); sprig((-1.25, 2.55, .08), -.55, 1.3, 12); bloom((-.84, 1.95, .16), .43, (.25, -.2, 0), 1, 'sun'); bloom((-.17, 2.2, .12), .27, (-.15, .3, 1), 2, 'daisy'); bloom((-1.0, 1.35, .1), .2, (-.2, -.25, 1), 4, 'daisy'); clover((.3, 1.98, .08), .2, (.1, .2, 0), 5, (.05, 2.5, .04))
        sprig((1.4, -2.35, .06), 2.55, 1.4, 21); leafy((1.35, -1.6, .04), 3.95, 1.2, 8); bloom((.86, -1.98, .13), .33, (-.25, -.25, 2), 3, 'daisy'); bloom((.36, -2.2, .1), .22, (-.2, .2, 2), 6, 'daisy'); clover((1.02, -1.5, .1), .21, (-.1, -.2, 0), 7, (1.3, -1.8, .04)); clover((.05, -2.02, .07), .14, (.1, .1, 1), 8, (.3, -2.3, .04)); rosary((-.72, -1.5, 0), .4, -.95, 3, .36)
    elif what == 'wide':
        cam(5.2, 5.2 * RH / RW)
        leafy((-2.75, .3, .05), 1.1, 1.5, 3); sprig((-2.8, .7, .06), .25, 1.8, 11); sprig((-2.5, 1.75, .08), -.85, 1.5, 12); bloom((-1.98, .95, .16), .46, (.25, -.2, 0), 1, 'sun'); bloom((-1.3, 1.25, .12), .29, (-.15, .3, 1), 2, 'daisy'); bloom((-2.2, .3, .1), .22, (-.2, -.25, 1), 4, 'daisy'); clover((-1.35, .78, .08), .2, (.1, .2, 0), 5, (-1.7, 1.0, .04))
        sprig((2.75, -1.5, .06), 2.5, 1.6, 21); leafy((2.7, -.75, .04), 3.95, 1.3, 8); bloom((2.02, -.98, .13), .36, (-.25, -.25, 2), 3, 'daisy'); bloom((1.45, -1.22, .1), .24, (-.2, .2, 2), 6, 'daisy'); clover((2.2, -.45, .1), .22, (-.1, -.2, 0), 7, (2.5, -.8, .04)); clover((1.12, -.95, .07), .15, (.1, .1, 1), 8, (1.4, -1.25, .04)); rosary((-1.95, -.85, 0), .46, -.35, 3, .4)
    lights()
else:
    S.render.film_transparent = True; m = paper(); cam(EW * 1.04, EW * 1.04 * RH / RW)
    if what == 'back': # ด้านในซอง บุลายดอก
        flat('b', rounded([(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)], .03), mat('liner', '#3f9a57', .85, bump='paper', vary=('#388f50', 5)))
    if what == 'front': # หน้าซองสามพับ
        flat('l', rounded([(-w2, -h2), (.02, -.02), (-w2, h2)], .035), m); flat('r', rounded([(w2, -h2), (w2, h2), (-.02, -.02)], .035), m, .002); flat('bt', rounded([(-w2 + .005, -h2), (w2 - .005, -h2), (0, .12)], .06), m, .016)
    if what == 'flap': flat('f', rounded([(-w2, h2), (0, h2 - TIP - .06), (w2, h2)], .07), m, .03)
    if what == 'seal': # ครั่งกลม ประทับกางเขนกลางโคลเวอร์สี่แฉก
        cam(.62, .62); wax = mat('wax', '#1f8a48', .24, 0, .05, .5, .7)
        def press(x, y): # บวกคือส่วนที่นูน: กางเขนกลาง ใบโคลเวอร์สี่ใบอยู่ระหว่างแขน
            best = max(min(.024 - abs(x), .158 - y, y + .172), min(.024 - abs(y - .03), .112 - abs(x))) * 7
            for k in range(4):
                a = k * 1.5708 + .7854; x2, y2 = x, y - .03; u, w = (x2 * math.cos(a) + y2 * math.sin(a) - .046) / .1, (-x2 * math.sin(a) + y2 * math.cos(a)) / .1
                if u > 0: lim = .6 * (u / .62) ** .8 if u < .62 else .6 * max(0, 1 - ((u - .62) / .4) ** 2.2) ** .5; best = max(best, min(lim - abs(w), 1.02 - .24 * math.exp(-(w / .14) ** 2) - u))
            return best
        def f(u, v):
            t = u * 6.28318; R_ = .262 * (1 + .03 * math.sin(3 * t + 1) + .022 * math.sin(5 * t + 2) + .012 * math.sin(8 * t)); r = v * R_; x, y = r * math.cos(t), r * math.sin(t); z = .075 * max(0, 1 - v ** 7) ** .5; q = r / .262; z -= .024 * (1 / (1 + math.exp((q - .76) / .016))); z += .027 * (1 / (1 + math.exp(-(press(x, y) - .05) / .026))) * (1 if q < .76 else 0); return Vector((x, y, z + .002 * noise.noise(Vector((x * 9, y * 9, 2)))))
        grid('s', 1, 1, 420, 200, f, wax)
    if what == 'posy': # ช่อดอกไม้ที่ล้นออกจากซอง ก้านอยู่ล่างกลางภาพ
        cam(3.2, 3.2 * RH / RW)
        for i, (x, an, L) in enumerate([(-.42, 2.3, 1.45), (-.2, 1.93, 1.6), (0, 1.57, 1.6), (.2, 1.22, 1.6), (.42, .85, 1.45), (-.55, 2.7, 1.05), (.55, .45, 1.05)]): sprig((x, -.95, .02 + .012 * i), an, L, 31 + i)
        for i, (x, an, L) in enumerate([(-.5, 2.45, 1.25), (.5, .7, 1.25), (-.2, 2.05, 1.4), (.3, 1.1, 1.4)]): leafy((x, -.9, .05), an, L, 41 + i)
        for i, (x, y, r, t, k) in enumerate([(-.66, -.16, .3, (-.1, -.35, 0), 'daisy'), (.68, -.14, .3, (-.1, .35, 1), 'daisy'), (-.34, .3, .25, (-.35, -.2, 2), 'daisy'), (.4, .32, .26, (-.35, .2, 3), 'daisy'), (.0, -.12, .45, (-.15, 0, .5), 'sun')]): bloom((x, y, .2 + .03 * i), r, t, 51 + i, k)
        for i, (x, y, r, t) in enumerate([(-.98, .2, .2, (0, -.3, 0)), (.98, .22, .19, (0, .3, 1)), (.04, .6, .2, (-.3, 0, .6)), (-.44, -.5, .17, (.2, 0, 1)), (.46, -.5, .17, (.2, 0, 0))]): clover((x, y, .26), r, t, 71 + i, (x * .3, -.95, .05))
    if what == 'clip': # โคลเวอร์ก้านเดียว วางมุมจดหมาย
        cam(1, 1); clover((-.1, .1, .05), .26, (.06, -.05, .3), 9, (-.02, -.44, .01)); cross((.16, .0, .2), .78, -.2)
    if what == 'sheet': # กระดาษจดหมาย
        cam(2.1, 2.1 * RH / RW); W_, H_ = 2.0, 2.1 * RH / RW - .1; flat('s', rounded([(-W_/2, -H_/2), (W_/2, -H_/2), (W_/2, H_/2), (-W_/2, H_/2)], .05), mat('sheet', '#fdfefc', .9, .1, bump='paper', vary=('#f6faf6', 1.5)))
    lights(what == 'sheet')
R = S.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SP; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; R.resolution_x, R.resolution_y = RW, RH; R.resolution_percentage = 100; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -.78
R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA' if R.film_transparent else 'RGB'; R.filepath = out; bpy.ops.render.render(write_still=True)
