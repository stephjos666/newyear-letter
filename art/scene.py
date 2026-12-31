# ภาพโต๊ะเขียนจดหมาย เรนเดอร์ด้วย Blender (bpy)  : python art/scene.py <ชั้นภาพ> <ไฟล์> <กว้าง> <สูง> <samples>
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
            for ax in 'XY': md = N.new('ShaderNodeMath'); md.operation = 'PINGPONG'; md.inputs[1].default_value = .17; L.new(sp.outputs[ax], md.inputs[0]); gt = N.new('ShaderNodeMapRange'); gt.inputs[1].default_value = .083; gt.inputs[2].default_value = .087; L.new(md.outputs[0], gt.inputs[0]); st.append(gt)
            sm = N.new('ShaderNodeMath'); sm.operation = 'ADD'; L.new(st[0].outputs[0], sm.inputs[0]); L.new(st[1].outputs[0], sm.inputs[1]); hf = N.new('ShaderNodeMath'); hf.operation = 'MULTIPLY'; hf.inputs[1].default_value = .5; L.new(sm.outputs[0], hf.inputs[0]); gx = N.new('ShaderNodeMix'); gx.data_type = 'RGBA'; gx.inputs[7].default_value = srgb(ging); L.new(hf.outputs[0], gx.inputs[0]); L.new(src, gx.inputs[6]); src = gx.outputs[2]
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
    rr = random.Random(seed); m = bpy.data.materials.get('euc') or mat('euc', '#9cb89a', .6, .3, .05, .3, vary=('#7fa184', 4)); pts = [Vector(at)]; a = ang
    for i in range(9): a += rr.uniform(-.05, .12); pts.append(pts[-1] + Vector((math.cos(a) * L / 9, math.sin(a) * L / 9, .012 if i < 5 else -.004)))
    tube(pts, .011, mat('es', '#8a6a55', .6), .4)
    for i in range(1, 10):
        for sg in (-1, 1):
            z = (.19 - .012 * i) * rr.uniform(.85, 1.1); al = ang + sg * rr.uniform(.8, 1.2) + (a - ang) * i / 9; p = pts[i]; bd = rr.uniform(.05, .22)
            def f(u, v): s = (u - .5) * 2; w = z * .5 * math.sin(math.pi * min(1, v * .96 + .02)) ** .6; x, y = v * z * 1.15, s * w; return p + Vector((math.cos(al) * x - math.sin(al) * y, math.sin(al) * x + math.cos(al) * y, .02 + bd * v * z * 1.6 - abs(s) * -.02 + .03 * v))
            grid('lf', 1, 1, 6, 8, f, m, solid=.004, sub=1)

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
def paper(): return mat('env', '#fffaf5', .86, .1, bump='paper', vary=('#fff3ec', 2.2))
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
    cl = mat('linen', '#fff3ee', .94, .2, spec=.1, bump='linen', vary=('#fdeae4', 1.6), ging='#f0a3ab'); LX, LY = (3.4, 5.4) if what == 'tall' else (6.6, 6.6) if what == 'plain' else (6.6, 4.4)
    def f(u, v): x, y = (u - .5) * LX, (v - .5) * LY; p = Vector((x * .55 + 3, y * .4 + x * .22, 1)); z = .16 * noise.fractal(p, .9, 2.1, 3); z += .055 * abs(noise.noise(Vector((x * 1.1 + y * .8, (y - x * .6) * .35, 4)))) ; return Vector((x, y, z * .75 - .09))
    grid('cloth', 1, 1, 260, 260, f, cl, sub=1)
    if what == 'plain': cam(4.4, 4.4)
    elif what == 'tall':
        cam(2.4, 4.8 if RH / RW >= 2 else 2.4 * RH / RW)
        leafy((-1.32, 1.35, .05), 1.05, 1.5, 3); sprig((-1.5, 1.62, .06), .25, 1.75, 11); sprig((-1.25, 2.6, .08), -.62, 1.3, 12); rose((-.86, 1.93, .1), .33, '#f2556a', '#d93a55', (.35, -.3, 0), 1); rose((-.28, 2.2, .07), .25, '#ffc9a8', '#f7a98c', (-.2, .4, 1), 2)
        sprig((1.4, -2.35, .06), 2.55, 1.5, 21); leafy((1.35, -1.55, .04), 3.95, 1.25, 8); rose((.83, -2.0, .08), .28, '#ffd9dc', '#f9b7c0', (-.3, -.35, 2), 3)
    else:
        cam(5.2, 5.2 * RH / RW)
        leafy((-2.75, .35, .05), 1.15, 1.6, 3); sprig((-2.8, .7, .06), .3, 1.9, 11); sprig((-2.5, 1.75, .08), -.9, 1.6, 12); rose((-2.0, .92, .1), .36, '#f2556a', '#d93a55', (.35, -.3, 0), 1); rose((-1.42, 1.25, .07), .27, '#ffc9a8', '#f7a98c', (-.2, .4, 1), 2)
        sprig((2.75, -1.5, .06), 2.5, 1.7, 21); leafy((2.7, -.75, .04), 3.95, 1.3, 8); rose((1.98, -1.02, .08), .31, '#ffd9dc', '#f9b7c0', (-.3, -.35, 2), 3)
    lights()
else:
    S.render.film_transparent = True; m = paper(); cam(EW * 1.04, EW * 1.04 * RH / RW)
    if what == 'back': # ด้านในซอง บุลายดอก
        flat('b', rounded([(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)], .03), mat('liner', '#f2808f', .85, bump='paper', vary=('#ee7686', 5)))
    if what == 'front': # หน้าซองสามพับ
        flat('l', rounded([(-w2, -h2), (.02, -.02), (-w2, h2)], .035), m); flat('r', rounded([(w2, -h2), (w2, h2), (-.02, -.02)], .035), m, .002); flat('bt', rounded([(-w2 + .005, -h2), (w2 - .005, -h2), (0, .12)], .06), m, .016)
    if what == 'flap': flat('f', rounded([(-w2, h2), (0, h2 - TIP - .06), (w2, h2)], .07), m, .03)
    if what == 'seal':
        cam(.62, .62); r0 = random.Random(3); ph = [r0.uniform(0, 6) for _ in range(5)]; red = mat('wax', '#e0213f', .2, 0, .05, .5, .8)
        def hp(t): x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t); return x * .0148, (y + 2.3) * .0150
        def f(u, v):
            t = u * 6.28318; x, y = hp(t); wob = 1 + .018 * math.sin(3 * t + ph[0]) + .012 * math.sin(5 * t + ph[1]); r = v * wob; z = .085 * (1 - v ** 3.2) ** .5; z -= .012 * math.exp(-((v - .74) / .035) ** 2); return Vector((x * r, y * r, z + .004 * noise.noise(Vector((x * r * 9, y * r * 9, 2)))))
        grid('s', 1, 1, 200, 90, f, red, sub=0)
    if what == 'posy': # ช่อดอกไม้ที่ล้นออกจากซอง ก้านอยู่ล่างกลางภาพ
        cam(3.2, 3.2 * RH / RW)
        for i, (x, an, L) in enumerate([(-.42, 2.3, 1.45), (-.2, 1.93, 1.6), (0, 1.57, 1.6), (.2, 1.22, 1.6), (.42, .85, 1.45), (-.55, 2.7, 1.05), (.55, .45, 1.05)]): sprig((x, -.95, .02 + .012 * i), an, L, 31 + i)
        for i, (x, an, L) in enumerate([(-.5, 2.45, 1.25), (.5, .7, 1.25), (-.2, 2.05, 1.4), (.3, 1.1, 1.4)]): leafy((x, -.9, .05), an, L, 41 + i)
        for i, (x, y, r, c, d, t) in enumerate([(-.62, -.2, .29, '#ffd9dc', '#f9b7c0', (-.1, -.35, 0)), (.64, -.16, .28, '#ffc9a8', '#f7a98c', (-.1, .35, 1)), (-.3, .2, .24, '#ffc9a8', '#f7a98c', (-.35, -.2, 2)), (.34, .24, .25, '#ffd9dc', '#f9b7c0', (-.35, .2, 3)), (.0, -.2, .37, '#f2556a', '#d93a55', (-.2, 0, .5))]): rose((x, y, .16 + .02 * i), r, c, d, t, 51 + i)
    if what == 'sheet': # กระดาษจดหมายขอบฉีก
        cam(2.1, 2.1 * RH / RW); W_, H_ = 2.0, 2.1 * RH / RW - .1; r0 = random.Random(9); P = []
        def side(a, b, n):
            a, b = Vector(a), Vector(b); d = (b - a).normalized(); nn = Vector((-d.y, d.x))
            for i in range(n): t = i / n; j = .011 * noise.fractal(Vector((a.x * 3 + t * 34, a.y * 5 + 1, .5)), .8, 2, 5); P.append(tuple(a + (b - a) * t + nn * j))
        side((-W_/2, -H_/2), (W_/2, -H_/2), 260); side((W_/2, -H_/2), (W_/2, H_/2), 420); side((W_/2, H_/2), (-W_/2, H_/2), 260); side((-W_/2, H_/2), (-W_/2, -H_/2), 420); o = flat('s', P, mat('sheet', '#fffdf8', .9, .1, bump='paper', vary=('#fff8f0', 1.5))); o.modifiers.remove(o.modifiers['b'])
    lights(what == 'sheet')
R = S.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SP; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; R.resolution_x, R.resolution_y = RW, RH; R.resolution_percentage = 100; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -.78
R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA' if R.film_transparent else 'RGB'; R.filepath = out; bpy.ops.render.render(write_still=True)
