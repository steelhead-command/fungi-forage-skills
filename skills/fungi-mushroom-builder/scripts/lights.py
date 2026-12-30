"""(e) Day / night / rain light sets and screen stills (EEVEE, transparent background), plus the hero beside a photo.

Light numbers are game-look choices [p], not fungus facts. Luke's rules (PLAN.md section 5): night = cool, low light;
rain = wet sheen and a darker cap; chanterelle: no light through the cap (so subsurface and the M1 rim glow are off).
Day = natural forest light (Luke, 29 Oct 2026: the M1 day light read flat): one soft warm key from the side, about 45 deg
up and a little behind the mushroom so the cap shades the upper stem, and a canopy-green sky over a dark litter floor
as the fill (about 3:1 key side : shadow side). Every set uses the sky-over-ground world, so undersides fall darker.
Still sizes [p]: Art/README.md says canvas sizes are not settled; these are first guesses to confirm on Luke's iPhone.
"""
import json
import math
import os
import subprocess

import bpy
import numpy as np
from mathutils import Vector

import fmb_common as fc

SIZES = {"shelf": 256, "card": 512, "profile": 1024}          # [p] px, square
LIGHTS = {
    "day":   dict(sun_dir=(-0.78, -0.25, 0.574), sun=2.8, sun_col=(1.0, 0.92, 0.80), sun_soft=4.0,
                  fill=0.45, fill_dir=(0.35, -0.85, 0.4), fill_col=(0.85, 0.92, 1.0),
                  world="#AEB8A8", ground="#86694A", world_k=0.9, wet=0.0),   # forest: warm key 35 deg up, cool fill,
                                                                               # warm litter bounce (round 2: no olive cast) [p]
    "night": dict(sun_dir=(-0.4, 0.3, 0.6), sun=1.2, sun_col=(0.62, 0.72, 1.0), sun_soft=1.2,
                  fill=0.12, fill_dir=(0.5, 0.6, 0.6), fill_col=(0.55, 0.65, 1.0),
                  world="#1C2638", ground="#202C40", world_k=0.6, wet=0.0),   # cool, low [p]
    "rain":  dict(sun_dir=(-0.3, -0.2, 0.9), sun=1.8, sun_col=(0.88, 0.92, 1.0), sun_soft=20.0,
                  fill=0.4, fill_dir=(0.5, 0.6, 0.6), fill_col=(0.8, 0.88, 1.0),
                  world="#8E9AA0", ground="#35362F", world_k=0.7, wet=1.0),   # overcast; wet sheen + darker cap [p]
}
WET = dict(albedo_k=0.72, rough_k=0.35, coat=0.5)                 # [p] rain on the cap top only
PITCH = 39                                                         # F1's view angle (build_m1.py)
HERO_PITCH = 12                                                    # [p] near side-on, shows stem, join and ridges
HERO_BG = (0.93, 0.925, 0.905)                                     # [p] plain light backdrop (sRGB) for the critics


def _mat(name, OUT, SP, wet, part, look, hero=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "st"
    uvo = uv.outputs["UV"]
    if look.get("uv_v_clamp"):
        # v held half a texel inside 0..1: the cap apex (v = 1) otherwise filters across the wrap into row 0, the soil-dark
        # foot, and draws a dark dot at the cap centre (Pacific golden round 2) [p]; off by default
        sx_ = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uvo, sx_.inputs[0])
        cl_ = nt.nodes.new("ShaderNodeClamp")
        cl_.inputs["Min"].default_value, cl_.inputs["Max"].default_value = 0.5 / 512, 1 - 0.5 / 512
        nt.links.new(sx_.outputs["Y"], cl_.inputs["Value"])
        cx_ = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sx_.outputs["X"], cx_.inputs["X"])
        nt.links.new(cl_.outputs[0], cx_.inputs["Y"])
        uvo = cx_.outputs[0]

    def img(fn, colour):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(OUT, fn), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        tc_ = look.get("tex_closest")
        if tc_ is True or (isinstance(tc_, list) and part in tc_):   # no mipmaps: where the cap's texel columns converge
            # at the apex, the GPU picks a coarse mip that averages the whole atlas (foot, stem, folds) and draws a dark
            # smudge and radial smear there; the stills' many TAA samples do the anti-aliasing instead (Pacific golden
            # round 2 realism) [p]; off by default. A list of parts (e.g. ["top"]) keeps the apex fix but leaves the
            # stem / foot filtered, so foot soil is not blocky (white chanterelle round 2 realism)
            t.interpolation = "Closest"
        nt.links.new(uvo, t.inputs["Vector"])
        return t.outputs["Color"]
    col = img(f"{SP}_colour.png", True)
    if part in ("stem", "foot") and look.get("stem_sat") is not None:
        # stills only: stem + foot saturation x stem_sat, so the profile's yellow -> brown stem hexes read as pale buff and
        # brown under the warm key, not saturated orange wood (bay bolete round 1, both critics) [p]; off by default
        hs_ = nt.nodes.new("ShaderNodeHueSaturation")
        hs_.inputs["Saturation"].default_value = look["stem_sat"]
        nt.links.new(col, hs_.inputs["Color"])
        col = hs_.outputs["Color"]
    if part == "top" and look.get("top_sat") is not None:
        # [saturation, value]: stills only, cap colour x these (dark honey fungus round 1, both critics: the darkest sourced
        # cap hex renders salmon under the warm key next to R2's red-brown) [p]; off by default
        hs2_ = nt.nodes.new("ShaderNodeHueSaturation")
        hs2_.inputs["Saturation"].default_value = look["top_sat"][0]
        hs2_.inputs["Value"].default_value = look["top_sat"][1]
        nt.links.new(col, hs2_.inputs["Color"])
        col = hs2_.outputs["Color"]
    rough = img(f"{SP}_rough.png", False)
    if part == "top":            # matte, finely velvety cap (S12) [p]
        if look.get("top_sheen"):
            bs.inputs["Sheen Weight"].default_value = look["top_sheen"]
            bs.inputs["Sheen Roughness"].default_value = 0.6
        if look.get("top_spec") is not None:
            bs.inputs["Specular IOR Level"].default_value = look["top_spec"]
    if part in ("stem", "foot") and look.get("stem_sheen"):
        # [weight, roughness]: a soft velvet rim on the stem and foot, so it reads finely hairy, not porcelain
        # (oyster round 1 myco: S4 "hairy to velvety") [p]; off by default
        bs.inputs["Sheen Weight"].default_value = look["stem_sheen"][0]
        bs.inputs["Sheen Roughness"].default_value = look["stem_sheen"][1]
        bs.inputs["Specular IOR Level"].default_value = look.get("stem_spec", 0.5)
        if len(look["stem_sheen"]) > 2:   # 3rd value: sheen tint hex (enoki round 2 myco: the default white sheen washed
            # the dark velvety stem pale tan in the hero) [p]; off by default
            bs.inputs["Sheen Tint"].default_value = tuple(fc.hexc(look["stem_sheen"][2])) + (1,)
    rough0 = rough
    wet_here = wet and part == "top"          # rain wets the cap top; the underside stays sheltered [p]
    if wet_here:
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        nt.links.new(col, mul.inputs[6])
        mul.inputs[7].default_value = (WET["albedo_k"],) * 3 + (1,)
        col = mul.outputs[2]
        mr = nt.nodes.new("ShaderNodeMath")
        mr.operation = "MULTIPLY"
        nt.links.new(rough, mr.inputs[0])
        mr.inputs[1].default_value = WET["rough_k"]
        rough = mr.outputs[0]
        bs.inputs["Coat Weight"].default_value = WET["coat"]
        bs.inputs["Sheen Weight"].default_value = 0.0
    nt.links.new(col, bs.inputs["Base Color"])
    nt.links.new(rough, bs.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "st"
    nt.links.new(img(f"{SP}_normal.png", False), nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    zc = look.get("zone_coat")
    if part == "top" and zc and not wet_here:
        # [weight, coat roughness, rough_lo, rough_hi]: clearcoat where the cap's roughness map is low (shelf: the
        # varnished zones, northern red belt round 1 myco, S2 "varnished zones"); full weight at rough_lo, none at
        # rough_hi, so the rough pale rim stays matte [p]; off by default
        mr_ = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(rough0, mr_.inputs["Value"])
        mr_.inputs["From Min"].default_value, mr_.inputs["From Max"].default_value = zc[3], zc[2]
        mr_.inputs["To Min"].default_value, mr_.inputs["To Max"].default_value = 0.0, zc[0]
        nt.links.new(mr_.outputs["Result"], bs.inputs["Coat Weight"])
        bs.inputs["Coat Roughness"].default_value = zc[1]
    pb = look.get("under_pore_bump")
    pst = None
    if part == "stem" and pb and len(pb) > 4 and pb[4] and look.get("_stem_z"):
        # 5th value [reach share, ragged k]: the pore field runs on down the top `reach` of the stem and fades out at a
        # ragged, uneven lower edge (no clean ring): decurrent tubes (blue knight round 1 myco: S3 "TUBES ... decurrent",
        # R4) [p]; off by default
        z0_, z1_ = look["_stem_z"]
        rch_ = pb[4][0] * (z1_ - z0_)
        tcs_ = nt.nodes.new("ShaderNodeTexCoord")
        sxs_ = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tcs_.outputs["Object"], sxs_.inputs[0])
        nzs_ = nt.nodes.new("ShaderNodeTexNoise")
        nzs_.inputs["Scale"].default_value = 0.8 * look.get("_cpu", 1.0)   # ~1.2 cm lobes along the edge [p]
        nzs_.inputs["Detail"].default_value = 4.0
        nt.links.new(tcs_.outputs["Object"], nzs_.inputs["Vector"])
        ed_ = nt.nodes.new("ShaderNodeMath")   # edge height = z1 - reach x (1 + ragged x (noise - 0.5) x 2)
        ed_.operation = "MULTIPLY_ADD"
        nt.links.new(nzs_.outputs["Fac"], ed_.inputs[0])
        ed_.inputs[1].default_value = 2 * pb[4][1] * rch_
        ed_.inputs[2].default_value = z1_ - rch_ * (1 + pb[4][1])
        dz_ = nt.nodes.new("ShaderNodeMath")
        dz_.operation = "SUBTRACT"
        nt.links.new(sxs_.outputs["Z"], dz_.inputs[0])
        nt.links.new(ed_.outputs[0], dz_.inputs[1])
        pst = nt.nodes.new("ShaderNodeMapRange")   # 0 below the edge -> 1 a short way above it [p]
        pst.inputs["From Min"].default_value, pst.inputs["From Max"].default_value = 0.0, 0.25 * rch_
        nt.links.new(dz_.outputs[0], pst.inputs["Value"])
    if pb and (part == "under" or pst is not None):
        # [cells per cm, strength, depth units]: stills and hero only (the 1024 px game maps cannot hold pores this
        # fine): a Voronoi pore field in object space at the sourced pore density, so the pore surface reads as an
        # even fine velvet, no UV pinch (northern red belt round 1, both critics) [p]; off by default
        tc_ = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = pb[0] * look.get("_cpu", 1.0)
        nt.links.new(tc_.outputs["Object"], vo.inputs["Vector"])
        bu = nt.nodes.new("ShaderNodeBump")
        bu.invert = True
        bu.inputs["Strength"].default_value = pb[1]
        if pst is not None:
            ms_ = nt.nodes.new("ShaderNodeMath")
            ms_.operation = "MULTIPLY"
            nt.links.new(pst.outputs["Result"], ms_.inputs[0])
            ms_.inputs[1].default_value = pb[1]
            nt.links.new(ms_.outputs[0], bu.inputs["Strength"])
        bu.inputs["Distance"].default_value = pb[2]
        nt.links.new(vo.outputs["Distance"], bu.inputs["Height"])
        nt.links.new(nm.outputs["Normal"], bu.inputs["Normal"])
        nt.links.new(bu.outputs["Normal"], bs.inputs["Normal"])
        if len(pb) > 3 and pb[3]:
            # 4th value: the tube mouths a little darker than the walls between them, so angular pores read at still
            # size (bay bolete; S9 "angular pores") [p]; off by default
            mr_ = nt.nodes.new("ShaderNodeMapRange")
            mr_.inputs["From Min"].default_value, mr_.inputs["From Max"].default_value = 0.08, 0.35
            mr_.inputs["To Min"].default_value, mr_.inputs["To Max"].default_value = 1.0, 1.0 - pb[3]
            nt.links.new(vo.outputs["Distance"], mr_.inputs["Value"])
            mu_ = nt.nodes.new("ShaderNodeMix")
            mu_.data_type = "RGBA"
            mu_.blend_type = "MULTIPLY"
            mu_.inputs[0].default_value = 1.0
            if pst is not None:
                nt.links.new(pst.outputs["Result"], mu_.inputs[0])
            nt.links.new(col, mu_.inputs[6])
            nt.links.new(mr_.outputs["Result"], mu_.inputs[7])
            nt.links.new(mu_.outputs[2], bs.inputs["Base Color"])
    psk = look.get("pore_speckle")
    if psk and (part == "under" or (part == "top" and len(psk) > 4 and psk[4] and look.get("_top_zt"))):
        # [dots per cm, dot share, dark k, hex, top band [lo, hi] (optional), bump strength (optional)]: stills and hero
        # only. A sourced pore density too fine for the still (noble polypore 20 per cm on an 85 cm conk: under a pixel,
        # averages out to a smooth plastic shell) still reads as a speckle of dark tube mouths in the field (round 1
        # myco: R1 / R3 speckled pore face and side): a coarser field of small round dark dots, a random share of the
        # cells, multiplied toward hex, with a matching dent. On "top" it covers only the side wall below the top
        # band's height shares (full below lo x top z, none above hi), where the hair mat stops. Dot size / share [p];
        # the pore density itself stays the sourced one in under_pore_bump. Off by default.
        tcp_ = nt.nodes.new("ShaderNodeTexCoord")
        vop_ = nt.nodes.new("ShaderNodeTexVoronoi")
        vop_.feature = "F1"
        vop_.inputs["Scale"].default_value = psk[0] * look.get("_cpu", 1.0)
        nt.links.new(tcp_.outputs["Object"], vop_.inputs["Vector"])
        dot_ = nt.nodes.new("ShaderNodeMapRange")      # round dot: 1 inside ~0.25 of a cell, soft 0.1 edge [p]
        dot_.inputs["From Min"].default_value, dot_.inputs["From Max"].default_value = 0.22, 0.32
        dot_.inputs["To Min"].default_value, dot_.inputs["To Max"].default_value = 1.0, 0.0
        nt.links.new(vop_.outputs["Distance"], dot_.inputs["Value"])
        gt_ = nt.nodes.new("ShaderNodeMath")           # only `share` of the cells carry a dot (random cell colour)
        gt_.operation = "LESS_THAN"
        nt.links.new(vop_.outputs["Color"], gt_.inputs[0])
        gt_.inputs[1].default_value = psk[1]
        dg_ = nt.nodes.new("ShaderNodeMath")
        dg_.operation = "MULTIPLY"
        nt.links.new(dot_.outputs["Result"], dg_.inputs[0])
        nt.links.new(gt_.outputs[0], dg_.inputs[1])
        fac_ = dg_.outputs[0]
        if part == "top":
            zt_ = look["_top_zt"]
            sxp_ = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tcp_.outputs["Object"], sxp_.inputs[0])
            bz_ = nt.nodes.new("ShaderNodeMapRange")
            bz_.inputs["From Min"].default_value = psk[4][0] * zt_
            bz_.inputs["From Max"].default_value = psk[4][1] * zt_
            bz_.inputs["To Min"].default_value, bz_.inputs["To Max"].default_value = 1.0, 0.0
            nt.links.new(sxp_.outputs["Z"], bz_.inputs["Value"])
            mb_ = nt.nodes.new("ShaderNodeMath")
            mb_.operation = "MULTIPLY"
            nt.links.new(fac_, mb_.inputs[0])
            nt.links.new(bz_.outputs["Result"], mb_.inputs[1])
            fac_ = mb_.outputs[0]
        fk_ = nt.nodes.new("ShaderNodeMath")
        fk_.operation = "MULTIPLY"
        nt.links.new(fac_, fk_.inputs[0])
        fk_.inputs[1].default_value = psk[2]
        mxp_ = nt.nodes.new("ShaderNodeMix")
        mxp_.data_type = "RGBA"
        nt.links.new(fk_.outputs[0], mxp_.inputs[0])
        cin_ = bs.inputs["Base Color"].links
        if cin_:
            nt.links.new(cin_[0].from_socket, mxp_.inputs[6])
        else:
            mxp_.inputs[6].default_value = bs.inputs["Base Color"].default_value
        mxp_.inputs[7].default_value = tuple(fc.hexc(psk[3])) + (1,)
        nt.links.new(mxp_.outputs[2], bs.inputs["Base Color"])
        if len(psk) > 5 and psk[5]:
            bup_ = nt.nodes.new("ShaderNodeBump")
            bup_.invert = True
            bup_.inputs["Strength"].default_value = psk[5]
            bup_.inputs["Distance"].default_value = 0.25 / max(psk[0] * look.get("_cpu", 1.0), 1e-6)
            nt.links.new(fac_, bup_.inputs["Height"])
            nin_ = bs.inputs["Normal"].links
            nt.links.new(nin_[0].from_socket if nin_ else nm.outputs["Normal"], bup_.inputs["Normal"])
            nt.links.new(bup_.outputs["Normal"], bs.inputs["Normal"])
    sb = look.get("stem_bump")
    if part in ("stem", "foot") and sb:
        # [cells per cm, strength, distance units]: stills and hero only, fine object-space noise bump on the stem and foot
        # so it reads finely hairy / matte velvet, not satin (enoki round 2 myco: S10 "fine hairs, velvety") [p]; off by default
        tc_ = nt.nodes.new("ShaderNodeTexCoord")
        no_ = nt.nodes.new("ShaderNodeTexNoise")
        no_.inputs["Scale"].default_value = sb[0] * look.get("_cpu", 1.0)
        no_.inputs["Detail"].default_value = 6.0
        no_.inputs["Roughness"].default_value = 0.7
        nt.links.new(tc_.outputs["Object"], no_.inputs["Vector"])
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = sb[1]
        bu.inputs["Distance"].default_value = sb[2]
        nt.links.new(no_.outputs["Fac"], bu.inputs["Height"])
        nt.links.new(nm.outputs["Normal"], bu.inputs["Normal"])
        nt.links.new(bu.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Subsurface Weight"].default_value = 0.0        # Luke: no light through the cap
    hc = look.get("hero_cap")
    if hero and hc and part in ("top", "under"):
        # round 2 (dung cannon myco: the capsule read mid-grey gunmetal under the hero key; S1 "black sporangia"):
        # [hex, roughness, specular level] replaces the head's colour map and roughness in the hero only [p]
        for k_ in ("Base Color", "Roughness"):
            for l_ in list(bs.inputs[k_].links):
                nt.links.remove(l_)
        bs.inputs["Base Color"].default_value = tuple(fc.hexc(hc[0])) + (1,)
        bs.inputs["Roughness"].default_value = hc[1]
        bs.inputs["Specular IOR Level"].default_value = hc[2]
    if look.get("stem_glass") and part in ("stem", "foot"):
        # odd forms with an unpigmented, clear stalk (dung cannon S2 "without pigmentation"; R1 water-clear vesicles):
        # a smooth, refractive, water-like stills material; the cap rule above still holds for the capsule [p]
        for l_ in list(bs.inputs["Roughness"].links):
            nt.links.remove(l_)
        # cutout stills: a fully clear stalk over a transparent film refracts only the world's litter colour (read as a
        # brown wooden spoon) and a part-clear one reads as cream plastic, so the stills make it see-through instead:
        # alpha low face-on, higher at the grazing edges (a water-clear bubble on the card); the hero, over real dung,
        # is refractive glass [p]
        bs.inputs["IOR"].default_value = 1.33
        bs.inputs["Roughness"].default_value = look.get("glass_rough", 0.06)
        bs.inputs["Specular IOR Level"].default_value = 0.5
        if hero:
            bs.inputs["Transmission Weight"].default_value = 1.0
            if look.get("glass_clear"):   # round 1 (dung cannon critics): water-clear, no milky cream albedo [p]
                for l_ in list(bs.inputs["Base Color"].links):
                    nt.links.remove(l_)
                bs.inputs["Base Color"].default_value = tuple(fc.hexc(look.get("glass_tint", "#FBFAF4"))) + (1,)
                for l_ in list(bs.inputs["Normal"].links):
                    nt.links.remove(l_)
        else:
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = look.get("glass_rim_w", 0.35)   # wider = a broader dark edge band [p]
            mr_ = nt.nodes.new("ShaderNodeMapRange")
            mr_.inputs["To Min"].default_value, mr_.inputs["To Max"].default_value = look.get("glass_alpha", [0.22, 0.95])
            nt.links.new(lw.outputs["Facing"], mr_.inputs["Value"])
            a_out = mr_.outputs["Result"]
            ff = look.get("glass_foot_fade")
            if ff:   # stalk end fades out over the bottom ff of the part's height: no cut-rod end on the card [p]
                tc_ = nt.nodes.new("ShaderNodeTexCoord")
                sx = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(tc_.outputs["Generated"], sx.inputs[0])
                fr = nt.nodes.new("ShaderNodeMapRange")
                fr.inputs["From Min"].default_value, fr.inputs["From Max"].default_value = 0.0, ff
                if part == "foot":   # the foot sits wholly inside the faded band [p]
                    fr.inputs["To Max"].default_value = 0.0
                nt.links.new(sx.outputs["Z"], fr.inputs["Value"])
                fm = nt.nodes.new("ShaderNodeMath")
                fm.operation = "MULTIPLY"
                nt.links.new(a_out, fm.inputs[0])
                nt.links.new(fr.outputs["Result"], fm.inputs[1])
                a_out = fm.outputs[0]
            gr_ = look.get("glass_ramp")
            if gr_:   # [[facing, hex, alpha], ...]: clear core, crisp dark refraction band at the edges, as a glass rod
                      # on a white card (round 1: a uniform low alpha read as white porcelain on white) [p]
                cr_c = nt.nodes.new("ShaderNodeValToRGB")
                cr_a = nt.nodes.new("ShaderNodeValToRGB")
                for cr_, vals in ((cr_c, [tuple(fc.hexc(h_)) + (1,) for _, h_, _ in gr_]),
                                  (cr_a, [(a__, a__, a__, 1) for _, _, a__ in gr_])):
                    els = cr_.color_ramp.elements
                    els[0].position, els[0].color = gr_[0][0], vals[0]
                    els[1].position, els[1].color = gr_[-1][0], vals[-1]
                    for i_ in range(1, len(gr_) - 1):
                        e_ = els.new(gr_[i_][0])
                        e_.color = vals[i_]
                    nt.links.new(lw.outputs["Facing"], cr_.inputs["Fac"])
                a_src = cr_a.outputs["Color"]
                if ff:
                    nt.links.new(a_src, fm.inputs[0])
                else:
                    a_out = a_src
            nt.links.new(a_out, bs.inputs["Alpha"])
            rim = nt.nodes.new("ShaderNodeMix")          # grazing edges darker, as a water drop's rim on a card
            rim.data_type = "RGBA"
            nt.links.new(lw.outputs["Facing"], rim.inputs["Factor"])
            if look.get("glass_body"):   # see-through body tint: cool grey glass, so it reads clear on a white card too [p]
                rim.inputs[6].default_value = tuple(fc.hexc(look["glass_body"])) + (1,)
            else:
                nt.links.new(bs.inputs["Base Color"].links[0].from_socket, rim.inputs[6])
            rim.inputs[7].default_value = tuple(fc.hexc(look.get("glass_rim", "#8C8A82"))) + (1,)
            nt.links.new((cr_c.outputs["Color"] if gr_ else rim.outputs[2]), bs.inputs["Base Color"])
            gk = look.get("glass_gloss")
            if gk:   # round 1: crisp highlights stay opaque over the see-through body (Principled alpha dims them) [p]
                out_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
                gl = nt.nodes.new("ShaderNodeBsdfGlossy")
                gl.inputs["Roughness"].default_value = look.get("glass_rough", 0.06)
                fz = nt.nodes.new("ShaderNodeFresnel")
                fz.inputs["IOR"].default_value = 1.33
                gm = nt.nodes.new("ShaderNodeMath")
                gm.operation = "MULTIPLY"
                nt.links.new(fz.outputs[0], gm.inputs[0])
                gm.inputs[1].default_value = gk
                nt.links.new(gm.outputs[0], gl.inputs["Color"])   # Fresnel-weighted: rims and catchlights only
                ad = nt.nodes.new("ShaderNodeAddShader")
                nt.links.new(bs.outputs[0], ad.inputs[0])
                nt.links.new(gl.outputs[0], ad.inputs[1])
                nt.links.new(ad.outputs[0], out_.inputs["Surface"])
            try:
                m.surface_render_method = "BLENDED"       # smooth alpha, no dither speckle
                m.use_transparency_overlap = False
            except AttributeError:
                pass
        try:
            m.use_raytrace_refraction = True
        except AttributeError:
            pass
    return m


def _world(sc, L):
    """Sky colour above, litter-floor colour below (smooth across the horizon), times world_k."""
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.3
    mr.inputs["From Max"].default_value = 0.6
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    mix.inputs[6].default_value = tuple(fc.hexc(L["ground"])) + (1,)
    mix.inputs[7].default_value = tuple(fc.hexc(L["world"])) + (1,)
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = L["world_k"]
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])


def _sky(L, plan, ln):
    """look day_sky: a hex for the day sky in the stills and hero instead of the canopy-green one. A yellowish-white
    skin under the green sky read olive on its shadow side (wine-colored pogie r2 myco) [p]; off by default"""
    s_ = (plan or {}).get("look", {}).get("day_sky")
    L = dict(L, world=s_) if s_ and ln == "day" else L
    g_ = (plan or {}).get("look", {}).get("day_ground")
    # day_ground: a hex for the day litter bounce instead of the warm brown one; the downward-facing hymenium of a grey /
    # blue species otherwise reads warm taupe (blue chanterelle round 1 myco) [p]; off by default
    return dict(L, ground=g_) if g_ and ln == "day" else L


def _lights(sc, L):
    for o in list(sc.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    for nm, d, e, c, ang, sh in (("SUN", L["sun_dir"], L["sun"], L["sun_col"], L["sun_soft"], True),
                                 ("FILL", L["fill_dir"], L["fill"], L["fill_col"], 20, False)):
        if e <= 0:
            continue
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy, ld.color, ld.angle, ld.use_shadow = e, c, math.radians(ang), sh
        ob = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(ob)
        ob.rotation_euler = (-Vector(d).normalized()).to_track_quat("-Z", "Y").to_euler()
    _world(sc, L)


def _camera(sc, parts, pitch):
    pts = [o.matrix_world @ v.co for o in parts.values() for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(hi - lo) * 1.25
    p = math.radians(pitch)
    fwd = Vector((0, math.cos(p), -math.sin(p)))
    cam.location = ctr - 5.0 * fwd
    cam.rotation_euler = (math.radians(90) - p, 0, 0)


def _setup(sc):
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 64
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = max(SIZES.values())


def _apply(parts, OUT, SP, plan, ln, hero=False):
    sz_ = None
    pb_ = plan.get("look", {}).get("under_pore_bump")
    if "stem" in parts and pb_ and len(pb_) > 4:   # stem z range (object space) for the decurrent pore band [p]
        zs_ = [v.co.z for v in parts["stem"].data.vertices]
        sz_ = (min(zs_), max(zs_))
    tz_ = None
    if "top" in parts and plan.get("look", {}).get("pore_speckle"):   # top z top (object space) for the side-wall band
        tz_ = max(v.co.z for v in parts["top"].data.vertices)
    for k, o in parts.items():
        o.data.materials.clear()
        o.data.materials.append(_mat(f"{SP}_{k}_{ln}", OUT, SP, LIGHTS[ln]["wet"], k,
                                     dict(plan.get("look", {}), _cpu=plan.get("cm_per_unit") or 1.0, _stem_z=sz_,
                                          _top_zt=tz_), hero))
        if "fuzz" in o.modifiers:
            o.data.materials.append(_FUZZ_MAT[0])


_FUZZ_MAT = [None]


def _stem_fuzz(parts, plan, log):
    """Stills and hero only (the game USDZ is exported before this): look key stem_fuzz [count, length cm, top share,
    hex]: short white hair strands on the stem and foot, densest at the foot and fading out at `top share` of the stem
    height, so the stem reads hairy to velvety (oyster round 2 myco: S4 "hairy to velvety"; realism: hairy white base)
    [p]. Legacy hair particles, rendered as strands by EEVEE. Once per run; off by default."""
    fz = plan.get("look", {}).get("stem_fuzz")
    # fz[5] (optional) = the parts that carry the hairs, first one sets the height share (bird's nest 31 Oct: no stem,
    # the shaggy outside wall is 'top': ["top", "foot"]); default ["stem", "foot"] as before [p]
    hp_ = list(fz[5]) if fz and len(fz) > 5 else ["stem", "foot"]
    if not fz or hp_[0] not in parts or "fuzz" in parts[hp_[0]].modifiers:
        return
    cnt, len_cm, share = fz[0], fz[1], fz[2]
    hug = fz[4] if len(fz) > 4 else 0.0
    cmu = plan.get("cm_per_unit") or 7.8
    zt = max(v.co.z for v in parts[hp_[0]].data.vertices)
    m = bpy.data.materials.new("stem_fuzz")
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = tuple(fc.hexc(fz[3] if len(fz) > 3 else "#F4EEE2")) + (1,)
    bs.inputs["Roughness"].default_value = 0.6
    cmk_ = fz[7] if len(fz) > 7 else 0.0
    cpath_ = os.path.join(plan.get("out_dir", ""), f"{plan.get('species', '')}_colour.png")
    if cmk_ and os.path.exists(cpath_):
        # fz[7] colour-map weight 0..1 (noble polypore 30 Oct: a fibre mat over patchy colour zones, S2 "white ... in
        # youth ... becoming cinnamon brown or darker ... often appearing green"): each strand takes the part's own
        # colour map at its root (emitter UV "st"), mixed with fz[3] by this weight; off by default [p]
        nt_ = m.node_tree
        uvn_ = nt_.nodes.new("ShaderNodeUVMap")
        uvn_.uv_map = "st"
        im_ = nt_.nodes.new("ShaderNodeTexImage")
        im_.image = bpy.data.images.load(cpath_, check_existing=True)
        nt_.links.new(uvn_.outputs["UV"], im_.inputs["Vector"])
        mx_ = nt_.nodes.new("ShaderNodeMix")
        mx_.data_type = "RGBA"
        mx_.inputs["Factor"].default_value = cmk_
        mx_.inputs[6].default_value = tuple(fc.hexc(fz[3] if len(fz) > 3 else "#F4EEE2")) + (1,)
        nt_.links.new(im_.outputs["Color"], mx_.inputs[7])
        nt_.links.new(mx_.outputs[2], bs.inputs["Base Color"])
    _FUZZ_MAT[0] = m
    for k in hp_:
        o = parts.get(k)
        if o is None:
            continue
        vg = o.vertex_groups.new(name="fuzz")
        zf_ = fz[8] if len(fz) > 8 else None   # [lo, hi] height shares: no hairs below lo x top height, full above hi
        # (noble polypore 30 Oct: the fibre mat covers the top, the rounded margin roll stays bare and pale, R1) [p]
        pt_ = fz[9] if len(fz) > 9 else None
        pw_ = None
        if pt_:   # fz[9] patches [patch cm, cover share, softness] (noble polypore round 1 realism: an even pelt read as
            # a shag rug / feather duster; R1 / R4 fibres in clumps with bare crust between): density x a smooth 3D
            # noise mask, hairs only on ~cover of the surface; the vertex spacing sets the smallest patch [p]
            Vp_ = np.array([tuple(v.co) for v in o.data.vertices]) * cmu
            nz_ = fc.vnoise3(Vp_, 1.0 / pt_[0], 211, octaves=2)
            th_ = float(np.quantile(nz_, 1 - pt_[1]))
            pw_ = np.clip((nz_ - th_) / max(pt_[2], 1e-6) + 0.5, 0.0, 1.0)
        for v in o.data.vertices:
            w = 1.0 if k == "foot" else max(0.0, 1.0 - v.co.z / max(share * zt, 1e-6)) ** 1.5
            if zf_:
                s_ = min(max((v.co.z - zf_[0] * zt) / max((zf_[1] - zf_[0]) * zt, 1e-6), 0.0), 1.0)
                w *= s_ * s_ * (3 - 2 * s_)
            if pw_ is not None:
                w *= float(pw_[v.index])
            if w > 0:
                vg.add([v.index], w, "REPLACE")
        o.modifiers.new("fuzz", "PARTICLE_SYSTEM")
        ps = o.particle_systems[-1]
        ps.vertex_group_density = "fuzz"
        st = ps.settings
        st.type = "HAIR"
        st.count = int(cnt * (0.35 if k == "foot" else 1.0))
        if plan.get("look", {}).get("fuzz_rand"):   # random roots (grey inkcap 30 Oct: the default jittered grid on a
            st.distribution = "RAND"                # stem with few, tall rows put the hairs in rings of beads) [p]
        st.hair_length = len_cm / cmu
        st.use_advanced_hair = True          # advanced hair: length = emission velocity (normal + random), not hair_length
        st.normal_factor = len_cm / cmu
        st.factor_random = 0.3 * len_cm / cmu
        st.root_radius, st.tip_radius, st.radius_scale = 1.0, 0.1, 0.0006
        st.material = 2
        st.display_step = st.render_step = 3
        st.child_type = "SIMPLE"
        st.rendered_child_count = 6
        st.child_radius = 0.004
        st.roughness_2 = 0.004
        st.roughness_endpoint = 0.002
        if hug:   # fz[4] hug 0..1 (wine cap round 2 myco: threads lie on the stem, not a bottle brush) [p]: on the stem
            # the strands start almost along the surface and run down it, on the foot they fan outward low; thinner,
            # wavy, with clumped children, so they read as curving mycelial threads
            ln_ = len_cm / cmu
            st.normal_factor = ln_ * (1 - hug) * (1.0 if k == "foot" else 0.5)
            st.object_align_factor = (0.0, 0.0, -ln_ * hug * (0.4 if k == "foot" else 1.0))
            st.factor_random = 0.15 * ln_
            st.radius_scale = 0.0006 * (1 - 0.75 * hug)
            st.render_step = st.display_step = 5
            st.kink = "WAVE"
            st.kink_amplitude = 0.4 * ln_
            st.kink_frequency = 3.0
            st.roughness_1 = 0.15 * ln_
            st.roughness_2 = 0.2 * ln_
            st.roughness_endpoint = 0.1 * ln_
            st.clump_factor = 0.4
        tf_ = fz[6] if len(fz) > 6 else None
        if tf_:   # fz[6] tufts [tuft radius cm, clump 0..1, curl 0..1, children] (bird's nest round 2 myco: stiff spikes
            # -> R1's curly woolly tufts): children gathered round each parent into a tuft, tips pinched together, with
            # a curl, so the coat reads as fleece, not a bottle brush [p]; off by default
            ln_ = len_cm / cmu
            st.child_type = "SIMPLE"
            st.child_radius = tf_[0] / cmu
            st.clump_factor, st.clump_shape = tf_[1], 0.3
            st.rendered_child_count = int(tf_[3]) if len(tf_) > 3 else 12
            st.kink = "CURL"
            st.kink_amplitude = tf_[2] * 0.6 * ln_
            st.kink_frequency = 2.0 + 2.0 * tf_[2]
            st.kink_shape = 0.2
            st.roughness_1 = 0.25 * ln_
            st.roughness_1_size = 0.5
            st.roughness_endpoint = 0.15 * ln_
            st.render_step = st.display_step = 5
    log("stills stem fuzz: %d strands (+ children), %.2f cm, to %.0f%% of the stem" % (cnt, len_cm, 100 * share))


def _stem_cords(parts, plan, log):
    """Stills and hero only (the game USDZ is exported before this): look key stem_cords [count, length cm, radius cm,
    hex]: a few thin root-like white cords leaving the stem base, running out and down with a gentle wave and thinning
    to the tip (spring fieldcap round 1 myco: S3 "base attached to white rhizomorphs"; count, length, radius [p]).
    Optional 5th value 1 = in the hero the cords lie on the ground surface, running out from the foot (dark honey
    fungus round 2: S8 "attached to long black rhizomorphs"); stills keep them hanging. Once per run; off by default."""
    sc_ = plan.get("look", {}).get("stem_cords")
    if not sc_ or "foot" not in parts or bpy.data.objects.get("stem_cords"):
        return
    import random
    cnt, len_cm, r_cm = int(sc_[0]), sc_[1], sc_[2]
    cmu = plan.get("cm_per_unit") or 7.8
    ln, rad = len_cm / cmu, r_cm / cmu
    o = parts["foot"]
    pts = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    zmin = pts[:, 2].min()
    cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
    rim = pts[pts[:, 2] > zmin + 0.6 * (pts[:, 2].max() - zmin)]
    rr = random.Random(int(plan.get("seed", 0)) + 7)
    cu = bpy.data.curves.new("stem_cords", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = rad, 2
    cu.use_fill_caps = True
    a0 = rr.uniform(0, 2 * math.pi)
    for k in range(cnt):
        a_ = a0 + 2 * math.pi * k / cnt + rr.uniform(-0.4, 0.4)
        r0 = float(np.percentile(np.hypot(rim[:, 0] - cx, rim[:, 1] - cy), 70)) * 0.85
        z0 = zmin + rr.uniform(0.0, 0.5) * (rim[:, 2].mean() - zmin)
        L_ = ln * rr.uniform(0.6, 1.0)
        drop = rr.uniform(0.25, 0.6)
        sp = cu.splines.new("POLY")
        n_ = 12
        sp.points.add(n_ - 1)
        ph, amp = rr.uniform(0, 6.28), rr.uniform(0.05, 0.12) * L_
        for i in range(n_):
            t = i / (n_ - 1)
            d_ = r0 + L_ * t
            w_ = amp * math.sin(3.0 * t * math.pi + ph) * t
            x = cx + d_ * math.cos(a_) - w_ * math.sin(a_)
            y = cy + d_ * math.sin(a_) + w_ * math.cos(a_)
            z = z0 - drop * L_ * t ** 1.4
            sp.points[i].co = (x, y, z, 1.0)
            sp.points[i].radius = 1.0 - 0.75 * t
    ob = bpy.data.objects.new("stem_cords", cu)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("stem_cords")
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = tuple(fc.hexc(sc_[3] if len(sc_) > 3 else "#F4EEE2")) + (1,)
    bs.inputs["Roughness"].default_value = 0.7
    if plan.get("look", {}).get("cord_spec") is not None:   # dark honey fungus W20 (myco: cords near-black, value
        # ~0.05-0.08, S8 "long black rhizomorphs"): the default sheen lifted black cords to mid-grey; off by default [p]
        bs.inputs["Specular IOR Level"].default_value = plan["look"]["cord_spec"]
        bs.inputs["Roughness"].default_value = 0.85
    cu.materials.append(m)
    log("stills stem cords: %d, %.2f cm long, %.3f cm thick" % (cnt, len_cm, 2 * r_cm))


def _flaps(parts, plan, log):
    """Stills and hero only (the game USDZ is exported before this; off by default). Questionable stropharia (30 Oct):
    look key margin_veil [count, length cm, width cm, hex, (curl max, cotton hairs)]: ragged white partial-veil scraps hanging from the cap margin
    (S1-type words "margin adorned with hanging white partial veil remnants"), toothed lower edges, each its own length;
    look key stem_scales [count, length cm, width cm, hex, top share, (fade, wool)]: small recurved flaps on the stem below top share
    of its height, tips curling out and up (S3-type "finely shaggy below [the ring]"). Sizes and counts [p]. One mesh
    per key, parented to its part so still_yaw / hero_yaw turn it too."""
    import random
    LK = plan.get("look", {})
    cmu = plan.get("cm_per_unit") or 7.8
    rr = random.Random(int(plan.get("seed", 0)) + 31)
    for key, pk in (("margin_veil", "top"), ("stem_scales", "stem")):
        fv = LK.get(key)
        o = parts.get(pk)
        if not fv or o is None or bpy.data.objects.get(key):
            continue
        cnt, ln, wd = int(fv[0]), fv[1] / cmu, fv[2] / cmu
        V = np.array([tuple(v.co) for v in o.data.vertices])
        cx, cy = V[:, 0].mean(), V[:, 1].mean()
        rad = np.hypot(V[:, 0] - cx, V[:, 1] - cy)
        ang = np.arctan2(V[:, 1] - cy, V[:, 0] - cx)
        verts, faces = [], []
        vt = LK.get("veil_tufts") if key == "margin_veil" else None
        # round 2 (myco + realism: an even sawtooth comb): {"clumps": n, "spread": share of a clump slot, "len": [lo, hi]
        # x length cm (log-uniform), "wool": jitter share, "top": scraps lying on the cap top inside the margin}: scraps
        # gather in uneven clumps with gaps, lengths vary widely, edges woolly; off by default [p]
        if vt:
            ncl = int(vt.get("clumps", 36))
            cl_a = sorted(rr.uniform(-math.pi, math.pi) for _ in range(ncl))
            cl_w = [rr.uniform(0.4, 1.6) for _ in range(ncl)]
        sfade = fv[5] if key == "stem_scales" and len(fv) > 5 else 0.0
        if key == "margin_veil":   # the margin row: lowest vertex of the outer cap in each angle bin
            outer = rad > 0.85 * rad.max()
            bins = 96
            rim = []
            for b in range(bins):
                a0 = -math.pi + 2 * math.pi * b / bins
                sel = outer & (ang >= a0) & (ang < a0 + 2 * math.pi / bins)
                if sel.any():
                    i = np.where(sel)[0][np.argmin(V[sel, 2])]
                    rim.append((math.atan2(V[i, 1] - cy, V[i, 0] - cx), V[i]))
            rim.sort(key=lambda t: t[0])
            ra = np.array([t[0] for t in rim])
            rp = np.array([t[1] for t in rim])
        else:
            zt = V[:, 2].max()
            share = fv[4] if len(fv) > 4 else 0.5
            # anchors at random points on random faces (lathe vertices sit in rows: flaps on them read as bands)
            polys = [pl for pl in o.data.polygons if pl.center.z < share * zt]
            if sfade:   # 6th value (round 2 realism: hard collar): density fades out over this share of the height
                # below the top share, so the shaggy zone has no clean step [p]
                polys = [pl for pl in polys if rr.random() < min(1.0, (share * zt - pl.center.z) / (sfade * zt))]
            if len(fv) > 6 and fv[6]:   # woolly (shiitake round 2: cards hanging below a tapered foot floated): no
                # anchor closer to the foot than one scale length, so no scale hangs past the stem end [p]
                polys = [pl for pl in polys if pl.center.z > V[:, 2].min() + ln]
        if vt and vt.get("top"):   # small woolly scraps lying flat on the cap top just inside the margin (R2) [p]
            tops = [pl for pl in o.data.polygons if pl.normal.z > 0.15 and
                    0.8 * rad.max() < math.hypot(pl.center.x - cx, pl.center.y - cy) < 0.95 * rad.max()]
        n_top = int(vt.get("top", 0)) if vt else 0
        for k in range(cnt + (n_top if n_top and tops else 0)):
            top_scrap = k >= cnt
            if top_scrap:
                pl = tops[rr.randrange(len(tops))]
                nrm_ = np.array(tuple(pl.normal))
                p = np.array(tuple(pl.center)) + nrm_ * 0.01 * ln
                rd_ = np.array([pl.center.x - cx, pl.center.y - cy, 0.0])
                rd_ /= max(np.linalg.norm(rd_), 1e-9)
                down = rd_ - nrm_ * rd_.dot(nrm_)      # down the cap slope, in the surface
                down /= max(np.linalg.norm(down), 1e-9)
                out = nrm_
                L_ = ln * rr.uniform(0.25, 0.6)
                curl, lift = 0.0, 0.0
            elif key == "margin_veil" and vt:
                c_ = rr.randrange(ncl)
                a_ = cl_a[c_] + rr.gauss(0, vt.get("spread", 0.3) * math.pi / ncl * cl_w[c_])
                j = int(np.argmin(np.abs(np.angle(np.exp(1j * (ra - a_))))))
                p = rp[j] + np.array([0, 0, 0.12 * ln])
                out = np.array([math.cos(a_), math.sin(a_), 0.0])
                down = np.array([0, 0, -1.0])
                lo_, hi_ = vt.get("len", [0.3, 3.0])
                L_ = ln * math.exp(rr.uniform(math.log(lo_), math.log(hi_))) * (0.6 + 0.4 * cl_w[c_])
                curl = rr.uniform(0.0, fv[4] if len(fv) > 4 else 0.25)
                lift = 0.0
            elif key == "margin_veil":
                ext = len(fv) > 4   # round 1 (myco: gappy fringe): angles stratified round the margin, no bare stretches
                a_ = (-math.pi + 2 * math.pi * (k + rr.random()) / cnt) if ext else rr.uniform(-math.pi, math.pi)
                j = int(np.argmin(np.abs(np.angle(np.exp(1j * (ra - a_))))))
                p = rp[j] + np.array([0, 0, 0.12 * ln])
                out = np.array([math.cos(a_), math.sin(a_), 0.0])
                down = np.array([0, 0, -1.0])
                L_ = ln * rr.uniform(0.35, 1.0) ** 1.5
                curl = rr.uniform(0.0, fv[4] if ext else 0.25)   # tip swings in under the margin (5th value: max)
                lift = 0.0
            else:
                pl = polys[rr.randrange(len(polys))]
                vi = list(pl.vertices)
                wts = np.array([rr.random() for _ in vi]) ** 2
                p = (V[vi] * (wts / wts.sum())[:, None]).sum(0)
                out = np.array(tuple(pl.normal))
                out = np.array([out[0], out[1], 0.0]) / max(math.hypot(out[0], out[1]), 1e-9)
                down = np.array([0, 0, -1.0])
                L_ = ln * rr.uniform(0.5, 1.0)
                curl = -rr.uniform(0.8, 1.3)           # negative: tip curls outward (recurved)
                lift = rr.uniform(1.3, 1.9)            # > 1: the tip turns back up the stem
                if len(fv) > 6 and fv[6]:   # woolly (7th value): patches lie down along the stem, tips barely lifted [p]
                    curl, lift = -rr.uniform(0.05, 0.25), rr.uniform(0.0, 0.3)
            tan = np.cross(down, out)
            W_ = wd * rr.uniform(0.4, 1.6)
            wool = vt.get("wool", 0.0) if vt else (fv[6] if key == "stem_scales" and len(fv) > 6 else 0.0)
            # stem_scales 7th value (shiitake round 1: "fibrous-woolly scales"): ragged woolly patches, not thorns [p]
            if top_scrap:
                W_ = wd * rr.uniform(0.8, 1.8)
            nu, nv = (7, 6) if wool else (5, 4)
            tips = [rr.uniform(0.2, 1.0) for _ in range(nu)]   # torn, toothed edge
            if wool:   # cottony: ragged tips without a regular point, each column its own length [p]
                tips = [rr.uniform(0.35, 1.0) ** 1.5 for _ in range(nu)]
            b0 = len(verts)
            for iu in range(nu):
                s = iu / (nu - 1) - 0.5
                for iv in range(nv):
                    v = iv / (nv - 1)
                    lv = v * L_ * (tips[iu] if iv == nv - 1 else (0.6 + 0.4 * tips[iu]) ** v)
                    w_ = W_ * (1 - (0.25 if wool else 0.55) * v)   # narrowing toward the torn tip
                    q = (p + tan * s * w_ + down * lv * (1 - lift * v) - out * curl * (lv ** 2) / max(L_, 1e-9)
                         + out * (0.02 if top_scrap else 0.08) * ln * math.sin(math.pi * v))
                    if wool and v > 0:   # woolly: crumpled in and out of the sheet, frayed sideways [p]
                        q = q + out * rr.gauss(0, wool * W_ * (0.3 if top_scrap else 1.0)) + tan * rr.gauss(0, 0.5 * wool * W_)
                    verts.append(tuple(q))
            faces += [(b0 + iu * nv + iv, b0 + iu * nv + iv + 1, b0 + (iu + 1) * nv + iv + 1, b0 + (iu + 1) * nv + iv)
                      for iu in range(nu - 1) for iv in range(nv - 1)]
        me = bpy.data.meshes.new(key)
        me.from_pydata(verts, [], faces)
        me.update()
        ob = bpy.data.objects.new(key, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = o
        so = ob.modifiers.new("thick", "SOLIDIFY")
        so.thickness = 0.015 / cmu
        ob.modifiers.new("sub", "SUBSURF").levels = 2 if vt else 1
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        bs = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = tuple(fc.hexc(fv[3])) + (1,)
        bs.inputs["Roughness"].default_value = 0.85
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = (160.0 if vt else 40.0) / cmu   # finer fibres on woolly tufts [p]
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = 0.8 if vt else 0.5
        nt.links.new(tx.outputs["Fac"], bu.inputs["Height"])
        nt.links.new(bu.outputs["Normal"], bs.inputs["Normal"])
        me.materials.append(m)
        if key == "margin_veil" and len(fv) > 5 and fv[5]:
            # 6th value: cottony hair strands on the scraps (realism round 1: cut-card teeth), same material [p]
            ob.modifiers.new("cotton", "PARTICLE_SYSTEM")
            st = ob.particle_systems[-1].settings
            st.type = "HAIR"
            st.count = int(fv[5])
            st.use_advanced_hair = True
            st.normal_factor = 0.12 * ln
            st.factor_random = 0.08 * ln
            st.root_radius, st.tip_radius, st.radius_scale = 1.0, 0.2, 0.0005
            st.material = 1
            st.display_step = st.render_step = 3
            st.child_type = "SIMPLE"
            st.rendered_child_count = 5
            st.child_radius = 0.03 * ln
            st.roughness_2 = 0.05 * ln
            st.clump_factor = 0.3
        log("stills %s: %d flaps, %.2f cm long, %.2f cm wide" % (key, cnt, fv[1], fv[2]))


def _tri_points(o, rr, keep=None):
    """Area-weighted random points on an object's triangles: [(p, normal, uv)] generator + total area (model units^2).
    keep(center, normal) filters triangles. Local coordinates (the caller parents its mesh to o)."""
    me = o.data
    me.calc_loop_triangles()
    uvl = me.uv_layers.get("st")
    tris, areas = [], []
    for lt in me.loop_triangles:
        c_, n_ = lt.center, lt.normal
        if keep and not keep(c_, n_):
            continue
        tris.append(lt)
        areas.append(lt.area)
    areas = np.array(areas)
    cum = np.cumsum(areas)

    def draw():
        lt = tris[int(np.searchsorted(cum, rr.random() * cum[-1]))]
        a_, b_ = rr.random(), rr.random()
        if a_ + b_ > 1:
            a_, b_ = 1 - a_, 1 - b_
        w = (1 - a_ - b_, a_, b_)
        p = sum((Vector(me.vertices[i].co) * w[k] for k, i in enumerate(lt.vertices)), Vector((0, 0, 0)))
        uv = (sum(uvl.data[l_].uv[0] * w[k] for k, l_ in enumerate(lt.loops)),
              sum(uvl.data[l_].uv[1] * w[k] for k, l_ in enumerate(lt.loops))) if uvl else (0.5, 0.5)
        return np.array(tuple(p)), np.array(tuple(lt.normal)), uv
    return draw, float(cum[-1]) if len(cum) else 0.0


def _attr_mat(name, rough, sheen=0.0, spec=0.5, coat=0.0, trans=0.0):
    """Principled material whose base colour is the per-corner colour attribute 'tcol' [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "tcol"
    nt.links.new(at.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        bs.inputs["Sheen Weight"].default_value = sheen
        bs.inputs["Sheen Roughness"].default_value = 0.5
    if coat:
        bs.inputs["Coat Weight"].default_value = coat
        bs.inputs["Coat Roughness"].default_value = 0.05
    if trans:
        bs.inputs["Transmission Weight"].default_value = trans
        bs.inputs["IOR"].default_value = 1.33
    return m


def _put_mesh(name, verts, faces, cols, parent, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ca = me.color_attributes.new("tcol", "FLOAT_COLOR", "CORNER")
    vc = np.asarray(cols, np.float32)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    ca.data.foreach_set("color", np.concatenate([vc[lv], np.ones((len(lv), 1), np.float32)], 1).ravel())
    for pl in me.polygons:
        pl.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    me.materials.append(mat)
    return ob


def _teeth(parts, OUT, SP, plan, log):
    """Stills and hero only (the game USDZ is exported before this; its maps carry the teeth as texture). Look key
    teeth_mesh {len_cm [next to the stem, at the margin], dia_cm, spacing_cm, stem_reach, hang} (red-juice tooth, 30 Oct
    2026; plan.py sets len_cm / dia_cm from the cited spine text, S3 "Spines 1 to 5mm long (shortest near to the cap
    margin) and less than 1mm in diameter; crowded, decurrent"): real tapering spines on the hymenium, blue-noise spaced,
    hanging between the surface normal and straight down (hang share), shorter toward the margin; they run on down the
    top stem_reach of the stem getting shorter patch by patch (decurrent: no seam at the join). Colour per spine from
    the colour map at its root. Spacing, hang, jitter [p] (teeth per cm unsourced). Once per run; off by default."""
    import random
    tm = plan.get("look", {}).get("teeth_mesh")
    o = parts.get("under")
    if not tm or o is None or bpy.data.objects.get("teeth") or not tm.get("len_cm"):
        return
    rr = random.Random(int(plan.get("seed", 0)) + 77)
    cmu = plan.get("cm_per_unit") or 7.8
    sp_ = tm.get("spacing_cm", 0.13) / cmu
    dia = tm.get("dia_cm", 0.07) / cmu * tm.get("dia_k", 1.0)   # dia_k: share of the plan's base width drawn, so finer
    # crowded spines stay inside the sourced "less than" bound (red-juice tooth round 1, both critics) [p]; default 1
    l_in, l_out = tm["len_cm"][0] / cmu, tm["len_cm"][1] / cmu
    hang, reach = tm.get("hang", 0.6), tm.get("stem_reach", 0.3)
    st_ = parts.get("stem")
    SV = np.array([tuple(v.co) for v in st_.data.vertices]) if st_ is not None else np.zeros((1, 3))
    zt = SV[:, 2].max()
    top_ = SV[SV[:, 2] > zt - 0.02 * max(zt, 1e-6)]
    cx, cy = top_[:, 0].mean(), top_[:, 1].mean()
    r0 = float(np.median(np.hypot(top_[:, 0] - cx, top_[:, 1] - cy)))
    UV_ = np.array([tuple(v.co) for v in o.data.vertices])
    rmax = float(np.hypot(UV_[:, 0] - cx, UV_[:, 1] - cy).max())
    colimg = fc.load_png(os.path.join(OUT, f"{SP}_colour.png"))
    H_, W_ = colimg.shape[:2]

    def col_at(uv):
        c_ = colimg[min(int(uv[1] * H_), H_ - 1), int(uv[0] * W_) % W_, :3]
        return np.where(c_ <= 0.04045, c_ / 12.92, ((c_ + 0.055) / 1.055) ** 2.4)
    srcs = [(o, None)]
    if st_ is not None and reach > 0:
        srcs.append((st_, lambda c_, n_: c_.z > zt * (1 - reach)))
    verts, faces, cols = [], [], []
    grid = {}
    md = 0.85 * sp_
    down = np.array([0.0, 0.0, -1.0])
    nseg = 6
    for obj, keep in srcs:
        draw, area = _tri_points(obj, rr, keep)
        if area <= 0:
            continue
        target = int(area / (0.866 * sp_ * sp_))
        tries, made = 0, 0
        while made < target and tries < target * 6:
            tries += 1
            p, n, uv = draw()
            key = (int(p[0] // md), int(p[1] // md), int(p[2] // md))
            if any(np.linalg.norm(q_ - p) < md for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                   for q_ in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ())):
                continue
            grid.setdefault(key, []).append(p)
            made += 1
            rt = np.clip((math.hypot(p[0] - cx, p[1] - cy) - r0) / max(rmax - r0, 1e-6), 0, 1)
            rf_ = tm.get("rim_free", 0.0)
            if tm.get("rim_wob"):   # sterile band of uneven width round the margin (red-juice tooth round 2 realism) [p]
                an_ = math.atan2(p[1] - cy, p[0] - cx)
                rf_ *= 1 + tm["rim_wob"] * (0.6 * math.sin(3 * an_ + 1.1) + 0.4 * math.sin(7 * an_ + 2.3))
            if obj is o and rt > 1 - rf_:   # sterile band at the margin (R2) [p]
                continue
            # len_pow > 1: spines stay short over more of the outer cap, longest only near the stem (red-juice tooth
            # round 2 myco, S3 "shortest near to the cap margin": no skirt of long spines at the rim) [p]; default 1
            ln = l_out + (l_in - l_out) * (1 - rt) ** tm.get("len_pow", 1.0)
            if obj is st_:   # decurrent: spines get shorter down the stem, each patch ending at its own height
                h_ = (p[2] - zt * (1 - reach)) / max(zt * reach, 1e-6)
                ln = l_in * np.clip(h_ * (0.6 + 0.8 * rr.random()), 0, 1)
                if ln < 0.15 * l_in:
                    continue
            ln *= rr.uniform(0.7, 1.25)
            d = hang * down + (1 - hang) * n + 0.18 * np.array([rr.gauss(0, 1), rr.gauss(0, 1), 0])
            d /= max(np.linalg.norm(d), 1e-9)
            a_ = np.cross(d, [0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0])
            a_ /= np.linalg.norm(a_)
            b_ = np.cross(d, a_)
            rb = 0.5 * dia * rr.uniform(0.75, 1.15)
            base = p - n * 0.6 * rb
            bend_ = tm.get("crook", 0.05) * ln * np.array([rr.gauss(0, 1), rr.gauss(0, 1), 0])   # a little crooked [p]
            i0 = len(verts)
            rings = tuple(tuple(r_) for r_ in tm.get("rings", ((0.0, 1.0), (0.4, 0.7), (0.75, 0.4))))   # conical [p]
            for t_, k_ in rings:
                cen = base + d * ln * t_ + bend_ * t_ * t_
                for j in range(nseg):
                    ang = 2 * math.pi * j / nseg
                    verts.append(cen + rb * k_ * (math.cos(ang) * a_ + math.sin(ang) * b_))
            verts.append(base + d * ln + bend_)
            for r_ in range(len(rings) - 1):
                for j in range(nseg):
                    a0, a1 = i0 + r_ * nseg + j, i0 + r_ * nseg + (j + 1) % nseg
                    faces.append((a0, a1, a1 + nseg, a0 + nseg))
            tip = len(verts) - 1
            for j in range(nseg):
                faces.append((i0 + 2 * nseg + j, i0 + 2 * nseg + (j + 1) % nseg, tip))
            c_ = col_at(uv) * rr.uniform(0.9, 1.08)
            tipk = tm.get("tip_k", 1.0)   # tips toward this share of the root colour [p]
            for t_, _ in rings:
                cols.extend([c_ * (1 + (tipk - 1) * t_)] * nseg)
            cols.append(c_ * tipk)
    if not verts:
        return
    m = _attr_mat("teeth", tm.get("rough", 0.75), sheen=tm.get("sheen", 0.15), spec=0.3)
    _put_mesh("teeth", verts, faces, cols, o, m)
    log("stills teeth: %d spines, %.2f-%.2f cm long, %.3f cm wide, %.3f cm apart" %
        (len(verts) // (3 * nseg + 1), tm["len_cm"][0], tm["len_cm"][1], dia * cmu, sp_ * cmu))


def _droplets(parts, plan, log):
    """Stills and hero only. Look key droplets {count, cm [min, max], hex [hexes], inner share, flat}: liquid droplets
    sitting on the cap top (red-juice tooth S6 "a pure white cap that exudes deep red droplets", S2 "Young caps often exude
    red liquid droplets"); colours from the profile's own sampled cap hexes (the red juice, R1), glossy liquid (the cap
    itself stays matte). Count, sizes, flattening [p]: no source gives them. Once per run; off by default."""
    import random
    dp = plan.get("look", {}).get("droplets")
    o = parts.get("top")
    if not dp or o is None or bpy.data.objects.get("droplets"):
        return
    rr = random.Random(int(plan.get("seed", 0)) + 91)
    cmu = plan.get("cm_per_unit") or 7.8
    V = np.array([tuple(v.co) for v in o.data.vertices])
    cx, cy = V[:, 0].mean(), V[:, 1].mean()
    R_ = float(np.hypot(V[:, 0] - cx, V[:, 1] - cy).max())
    inner = dp.get("inner", 0.85)
    draw, _ = _tri_points(o, rr, lambda c_, n_: n_.z > 0.45 and math.hypot(c_.x - cx, c_.y - cy) < inner * R_)
    verts, faces, cols = [], [], []
    hexes = [np.array(fc.hexc(h)) for h in dp.get("hex", ["#BF3F2C", "#733936"])]
    placed = []
    nu, nv = 24, 7
    npool = int(dp.get("pools", [0, 0, 0])[0])   # pools [count, cm min, cm max, flat]: flat irregular juice films
    # where droplets ran together (R1, R3) [p]
    for k_ in range(int(dp.get("count", 30)) + npool):
        p, n, _uv = draw()
        pool = k_ >= int(dp.get("count", 30))
        lo_, hi_ = (dp["pools"][1], dp["pools"][2]) if pool else dp["cm"]
        r = math.exp(rr.uniform(math.log(lo_), math.log(hi_))) / cmu
        if any(np.linalg.norm(q_ - p) < 0.9 * (r + rq_) for q_, rq_ in placed):
            continue
        placed.append((p, r))
        fl = (dp["pools"][3] if pool else dp.get("flat", 0.55)) * rr.uniform(0.85, 1.15)
        wob = 0.14 if pool else 0.05
        a_ = np.cross(n, [1.0, 0.0, 0.0])
        a_ /= max(np.linalg.norm(a_), 1e-9)
        b_ = np.cross(n, a_)
        i0 = len(verts)
        for i in range(1, nv + 1):   # dome from the rim (i=1 .. nv-1) to the top pole (nv); base ring slightly sunk
            el = math.pi / 2 * (i - 1) / (nv - 1)
            for j in range(nu if i < nv else 1):
                az = 2 * math.pi * j / nu
                rr_ = r * math.cos(el) * (1 + wob * (0.6 * math.sin(3 * az + r * 50) + 0.4 * math.sin(5 * az + r * 90)))
                verts.append(p + n * (fl * r * math.sin(el) - 0.15 * fl * r) + rr_ * (math.cos(az) * a_ + math.sin(az) * b_))
        for i in range(nv - 2):
            for j in range(nu):
                a0, a1 = i0 + i * nu + j, i0 + i * nu + (j + 1) % nu
                faces.append((a0, a1, a1 + nu, a0 + nu))
        tip = len(verts) - 1
        for j in range(nu):
            faces.append((i0 + (nv - 2) * nu + j, i0 + (nv - 2) * nu + (j + 1) % nu, tip))
        faces.append(tuple(i0 + j for j in range(nu - 1, -1, -1)))
        c_ = hexes[rr.randrange(len(hexes))] * rr.uniform(0.85, 1.05)
        rd_ = dp.get("rim_dark", 0.0)   # darker only at the drop's edge, bright juice in its middle (red-juice tooth
        # round 1 myco: S6 "deep red droplets", not maroon-black discs) [p]; off by default
        if rd_:
            for i in range(1, nv + 1):
                el = math.pi / 2 * (i - 1) / (nv - 1)
                cols.extend([c_ * (1 - rd_ * (1 - math.sin(el)) ** 2)] * (nu if i < nv else 1))
        else:
            cols.extend([c_] * (len(verts) - i0))
    if not verts:
        return
    m = _attr_mat("droplets", 0.04, spec=0.7, coat=0.3, trans=dp.get("trans", 0.0))
    _put_mesh("droplets", verts, faces, cols, o, m)
    log("stills droplets: %d, %.2f-%.2f cm" % (len(placed), dp["cm"][0], dp["cm"][1]))


def _stats(path, log, tag):
    a = fc.load_png(path)
    op = a[:, :, 3] > 0.5
    rgb = a[:, :, :3][op]
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    log("stats", tag, "opaque px", int(op.sum()), "mean lum %.3f" % lum.mean(), "p5 %.3f p95 %.3f" % tuple(np.percentile(lum, [5, 95])),
        "clipped %.4f" % float((rgb.max(1) >= 0.995).mean()))


def _stills_disp(parts, OUT, SP, plan, log):
    """Stills and hero only (build.py exports the game USDZ before this): when build.py wrote <sp>_disp.png (look key
    shag_disp_cm, e.g. the shaggy ink cap), subdivide the cap top and displace it along its normals so the scales lift
    off the surface and roughen the outline (shaggy ink cap critic round 2) [p]. Same for the underside when it wrote
    <sp>_disp_under.png (look key under_disp_cm: folds as real ridges, Pacific golden round 1; disp_under_levels).
    Once per run; no-op otherwise."""
    try:
        rep = json.load(open(os.path.join(OUT, "report.json")))
    except (OSError, ValueError):
        rep = {}
    lk = plan.get("look", {})
    for part, fname, rkey, lv in (("top", f"{SP}_disp.png", "disp_units", lk.get("disp_levels", 3)),
                                  ("under", f"{SP}_disp_under.png", "disp_under_units", lk.get("disp_under_levels", 3)),
                                  # stem_pit_disp_cm (saffron milk cap round 2): stem + foot share one map, same levels,
                                  # so their shared boundary stays matched; negative strength = dents [p]
                                  ("stem", f"{SP}_disp_stem.png", "disp_stem_units", lk.get("disp_stem_levels", 2)),
                                  ("foot", f"{SP}_disp_stem.png", "disp_stem_units", lk.get("disp_stem_levels", 2))):
        o = parts.get(part)
        pth = os.path.join(OUT, fname)
        du = rep.get(rkey)
        if o is None or not os.path.exists(pth) or "disp" in o.modifiers or not du:
            continue
        ca = o.data.attributes.get("custom_normal")      # welded seam normals would hide the displaced shading
        if ca is not None:
            o.data.attributes.remove(ca)
        ss = o.modifiers.new("disp_subd", "SUBSURF")
        ss.levels = ss.render_levels = lv
        tx = bpy.data.textures.new(fname[:-4], "IMAGE")
        tx.image = bpy.data.images.load(pth, check_existing=True)
        tx.image.colorspace_settings.name = "Non-Color"
        tx.extension = "REPEAT"
        d = o.modifiers.new("disp", "DISPLACE")
        d.texture, d.texture_coords, d.uv_layer, d.direction = tx, "UV", "st", "NORMAL"
        d.mid_level, d.strength = 0.0, du
        log("stills displacement on the %s: %.5f units, subdiv %d" % (part, du, ss.levels))
        if part == "under" and lk.get("disp_subd_all"):   # the other parts get the same subdivision, so the shared
            # boundary curves stay identical (no crease / crack line where the subdivided folds meet the stem; white
            # chanterelle round 1, seam at the stem join) [p]; off by default
            for pn_, po_ in parts.items():
                if pn_ != part and po_ is not None and not any(m_.type == "SUBSURF" for m_ in po_.modifiers):
                    sa_ = po_.modifiers.new("disp_subd", "SUBSURF")
                    sa_.levels = sa_.render_levels = lv


def _back_plug(parts, plan, log):
    """Stills and hero only (the game USDZ is exported before this; in the game the back sits against the wood): look
    key back_plug [hex, roughness, bulge cm, noise cm] closes a shelf's open back (the lens-shaped attachment in the
    wood plane x = 0) with a rounded, rough attachment face that bulges bulge cm back, so a lone bracket does not show
    a straight knife-cut back (northern red belt round 1 realism). Parented to the cap top, so still_yaw turns it too.
    Colour: the profile's flesh words (S5 "creamy ... leathery to woody") -> a profile hex; sizes [p]. Off by default."""
    bp = plan.get("look", {}).get("back_plug")
    top = parts.get("top")
    if not bp or top is None or "back_plug" in bpy.data.objects:
        return
    import bmesh
    Mi = np.linalg.inv(np.array(top.matrix_world))
    pts = []
    for o in parts.values():
        bm = bmesh.new()
        bm.from_mesh(o.data)
        M = np.array(o.matrix_world)
        for e in bm.edges:
            if e.is_boundary:
                for v in e.verts:
                    w = M @ np.array(tuple(v.co) + (1.0,))
                    pts.append((Mi @ w)[:3])
        bm.free()
    pts = np.array(pts)
    pts = pts[np.abs(pts[:, 0]) < 0.004]
    pts = np.unique(np.round(pts, 5), axis=0)
    if len(pts) < 6:
        log("back_plug: no open back found")
        return
    c = pts.mean(0)
    loop = pts[np.argsort(np.arctan2(pts[:, 2] - c[2], pts[:, 1] - c[1]))]
    cmu = 1.0 / (plan.get("cm_per_unit") or 1.0)
    bulge, nz = bp[2] * cmu, bp[3] * cmu
    K, n = 7, len(loop)
    rr = np.random.RandomState(11)
    ph = rr.uniform(0, 6.3, 6)
    verts = []
    for k in range(K):
        s = k / K
        for p in loop:
            q = c + (p - c) * (1 - s)
            x = -bulge * math.sqrt(max(1 - (1 - s) ** 2, 0.0))
            if k:   # torn, lumpy attachment face [p]
                x += nz * s * math.sin(1.3 * q[1] / cmu + ph[0]) * math.sin(2.1 * q[2] / cmu + ph[1])
            verts.append((x, q[1], q[2]))
    verts.append((-bulge, c[1], c[2]))
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
             for k in range(K - 1) for i in range(n)]
    faces += [((K - 1) * n + i, (K - 1) * n + (i + 1) % n, K * n) for i in range(n)]
    me = bpy.data.meshes.new("back_plug")
    me.from_pydata(verts, [], faces)
    me.update()
    if me.polygons[len(me.polygons) // 2].normal.x > 0:   # face back, into the wood side
        me.flip_normals()
    me.shade_smooth()
    m = bpy.data.materials.new("back_plug")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexNoise")
    tx.inputs["Scale"].default_value = 3.0 / cmu
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    base = tuple(fc.hexc(bp[0])) + (1,)
    ramp.color_ramp.elements[0].color = tuple(x * 0.62 for x in base[:3]) + (1,)
    ramp.color_ramp.elements[1].color = base
    nt.links.new(tx.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = bp[1]
    bu = nt.nodes.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.6
    tx2 = nt.nodes.new("ShaderNodeTexNoise")
    tx2.inputs["Scale"].default_value = 12.0 / cmu
    nt.links.new(tx2.outputs["Fac"], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], bs.inputs["Normal"])
    me.materials.append(m)
    ob = bpy.data.objects.new("back_plug", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = top
    log("back_plug: %d loop points, bulge %.2f cm" % (n, bp[2]))


def _glint(sc, plan, L, hero=False):
    """look key glint [energy, angle deg, hero share] (off by default): a specular-only sun at the camera's mirror direction about
    the vertical, so up-facing glossy parts (a varnished shelf top: northern red belt round 1 myco, S2 "varnished zones")
    show a highlight without lighting anything else; energy follows the set's key [p]."""
    gl = plan.get("look", {}).get("glint")
    if not gl or sc.camera is None:
        return
    v = (sc.camera.rotation_euler.to_matrix() @ Vector((0, 0, -1))).normalized()
    r_in = -v + 2 * v.z * Vector((0, 0, 1))
    ld = bpy.data.lights.new("GLINT", "SUN")
    ld.energy = gl[0] * L["sun"] / LIGHTS["day"]["sun"] * ((gl[2] if len(gl) > 2 else 1.0) if hero else 1.0)
    ld.angle = math.radians(gl[1])
    ld.color = L["sun_col"]
    ld.diffuse_factor, ld.specular_factor, ld.use_shadow = 0.0, 1.0, False
    ob = bpy.data.objects.new("GLINT", ld)
    sc.collection.objects.link(ob)
    ob.rotation_euler = r_in.to_track_quat("-Z", "Y").to_euler()


def render_stills(parts, OUT, SP, plan, log):
    sc = bpy.context.scene
    _back_plug(parts, plan, log)
    _stills_disp(parts, OUT, SP, plan, log)
    _stem_fuzz(parts, plan, log)
    _stem_cords(parts, plan, log)
    _flaps(parts, plan, log)
    _teeth(parts, OUT, SP, plan, log)
    _droplets(parts, plan, log)
    _setup(sc)
    if plan.get("look", {}).get("stem_glass"):   # refraction through a clear stalk needs EEVEE raytracing [p]
        sc.eevee.use_raytracing = True
    syaw = plan.get("look", {}).get("still_yaw")
    if syaw:   # turn the fruit body for the stills (shelf: a bracket seen side-on hides its zoned top; 3/4 view) [p]
        for o in parts.values():
            o.rotation_euler[2] = math.radians(syaw)
        bpy.context.view_layer.update()
    _camera(sc, parts, plan.get("look", {}).get("still_pitch", PITCH))   # still_pitch: lower view for tall finds (the
    # 39 deg view foreshortens a long stem; questionable stropharia round 2) [p]; off by default
    st_ = plan.get("look", {}).get("still_samples")
    if st_:   # more anti-aliasing samples and a wider pixel filter for fine displaced folds at grazing angles (Pacific
        # golden round 2 realism: zig-zag stepping on the fold ends) [p]; off by default
        sc.eevee.taa_render_samples = int(st_[0])
        sc.render.filter_size = float(st_[1])
    sd = os.path.join(OUT, "stills")
    os.makedirs(sd, exist_ok=True)
    made = []
    for ln, L in LIGHTS.items():
        L = _sky(L, plan, ln)
        _lights(sc, L)
        _glint(sc, plan, L)
        _apply(parts, OUT, SP, plan, ln)
        big = os.path.join(sd, f"{SP}_{ln}_profile.png")
        sc.render.filepath = big
        bpy.ops.render.render(write_still=True)
        made.append(big)
        _stats(big, log, ln)
        for sz_name, px in SIZES.items():
            if px == max(SIZES.values()):
                continue
            dst = os.path.join(sd, f"{SP}_{ln}_{sz_name}.png")
            subprocess.run(["sips", "-Z", str(px), big, "--out", dst], check=True, capture_output=True)
            made.append(dst)
        log("still", ln)
    up = plan.get("look", {}).get("under_still_pitch")
    if up is not None:   # gilled / pored: an extra day view from below the rim so the critics can see the underside [p]
        _camera(sc, parts, up)
        g_ = plan.get("look", {}).get("day_ground")   # day_ground only (day_sky stays off here, as before) [p]
        _lights(sc, dict(LIGHTS["day"], ground=g_) if g_ else LIGHTS["day"])
        uf = plan.get("look", {}).get("under_fill")
        if uf:   # [energy, hex]: a soft neutral light from the camera side, so the underside view shows the gills' own
                 # colour, not the warm litter bounce (oyster round 1 myco: gills read tan-brown) [p]; off by default
            ld = bpy.data.lights.new("UNDER_FILL", "SUN")
            ld.energy, ld.color, ld.angle, ld.use_shadow = uf[0], tuple(fc.hexc(uf[1])), math.radians(30), False
            ob = bpy.data.objects.new("UNDER_FILL", ld)
            sc.collection.objects.link(ob)
            ob.rotation_euler = sc.camera.rotation_euler.copy()
        _apply(parts, OUT, SP, plan, "day")
        dst = os.path.join(sd, f"{SP}_day_under.png")
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        made.append(dst)
        log("still", "day_under", up)
        _camera(sc, parts, plan.get("look", {}).get("still_pitch", PITCH))
    json.dump({"lights": LIGHTS, "wet": WET, "sizes_px": SIZES, "pitch_deg": PITCH, "hero_pitch_deg": HERO_PITCH,
               "note": "all light numbers are game-look placeholders [p]"}, open(os.path.join(OUT, "lights.json"), "w"), indent=1)
    return made


_LUMPS = [0.0]   # hero_lumps (dung hero): big low-frequency lumps on the ground, x the model height; 0 = off [p]
_BODY_PTS = [None]   # the subject's world vertices, set by _hero_set (needle keep-out) [p]
_CONE = [None]   # hero cone (fir-cone mushroom): litter, moss and needles are kept out of its footprint [p]


def _in_cone(x, y):
    C = _CONE[0]
    if not C:
        return False
    dx, dy = x - C["c"][0], y - C["c"][1]
    al = dx * C["a"][0] + dy * C["a"][1]
    pr = abs(dx * C["a"][1] - dy * C["a"][0])
    u = 2 * al / C["Lc"]
    return abs(u) < 1.0 and pr < 0.95 * C["Rc"] * math.sqrt(max(1 - u * u, 0.0))


def _ground_h(X, Y, fx, fy, rf, hgt, base):
    """Ground height (model units): humus undulation + a low irregular mound the foot is sunk in [p]."""
    sh = np.shape(X)
    X, Y = np.ravel(X), np.ravel(Y)
    P = np.stack([X, Y, np.zeros_like(X)], -1)
    d = np.hypot(X - fx, Y - fy)
    z = base + 0.035 * hgt * (fc.vnoise3(P, 2.2, 61, octaves=3) - 0.5) + 0.012 * hgt * (fc.vnoise3(P, 14.0, 62, octaves=2) - 0.5)
    mound = np.exp(-(d / (2.4 * rf)) ** 2) * (0.8 + 0.4 * fc.vnoise3(P, 9.0, 63))
    collar = np.exp(-(d / (1.35 * rf)) ** 2) * (0.6 + 0.8 * fc.vnoise3(P, 30.0, 64))   # soil pushed up round the foot
    if _LUMPS[0]:   # lumpy dung pats rising behind the subject, flat at the foot so the base stays in view
        z = z + _LUMPS[0] * hgt * (fc.vnoise3(P, 0.35, 65, octaves=2) - 0.35) * np.clip(d / (2.5 * hgt), 0, 1) ** 1.5
    return (z + 0.055 * hgt * mound + 0.03 * hgt * collar).reshape(sh)


def _mesh_obj(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    me.update()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def _random_mat(name, hexes, rough, bump=0.0):
    """One material, a different colour per object (Object Info random through a ramp of the given hexes)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, tuple(fc.hexc(hexes[0])) + (1,)
    els[1].position, els[1].color = 1.0, tuple(fc.hexc(hexes[-1])) + (1,)
    for i, h in enumerate(hexes[1:-1], 1):
        e = els.new(i / (len(hexes) - 1))
        e.color = tuple(fc.hexc(h)) + (1,)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 40.0
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], mx.inputs[0])
    mx.inputs[1].default_value = 0.25
    nt.links.new(oi.outputs["Random"], mx.inputs[2])
    nt.links.new(mx.outputs[0], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.2
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _hero_set(sc, parts, cpu, plan=None):
    """Hero only (not the game export). Luke (chanterelle, 29 Oct): a real forest-floor base, never a flat smeared plane
    with prop pebbles. Displaced humus ground (the profile's own soil photo when plan texture.hero_ground has one, else
    noise), the foot sunk in a low irregular mound, 3D fallen leaves (some tucked against the foot) and grass blades,
    blurred forest backdrop, perspective camera with shallow focus. Counts and sizes are drawing choices [p]."""
    import random
    pts = np.array([tuple(o.matrix_world @ v.co) for o in parts.values() for v in o.data.vertices])
    zmin, zmax = pts[:, 2].min(), pts[:, 2].max()
    hgt = zmax - zmin
    LKs_ = ((plan or {}).get("look") or {}).get("hero_sink", 0.02)
    low = pts[pts[:, 2] < zmin + max(0.03, LKs_ + 0.01) * hgt]
    mv_ = ((plan or {}).get("look") or {}).get("_main_verts")
    if mv_:   # cluster model without a shared base: foot point from the main body only (bitter oyster gate 1) [p]
        pm_ = np.array([tuple(o.matrix_world @ v.co) for k_, o in parts.items() for v in o.data.vertices[:mv_.get(k_, 0)]])
        low = pm_[pm_[:, 2] < pm_[:, 2].min() + max(0.03, LKs_ + 0.01) * hgt]
    fx, fy = low[:, 0].mean(), low[:, 1].mean()
    rf = float(np.percentile(np.hypot(low[:, 0] - fx, low[:, 1] - fy), 90))
    LK0 = (plan or {}).get("look") or {}
    # hero_sink: share of the height under the ground line (wine cap: grown in a deep chip bed, S4/S8 stems partly buried;
    # how much shows is unsourced) [p]; default 0.02 = the old ground line
    base = zmin + LK0.get("hero_sink", 0.02) * hgt
    cmu = 1.0 / cpu                                               # 1 cm in model units
    wood = None
    if LK0.get("hero_substrate") == "wood":   # wood species: the foot grows out of a log lying on the litter [p]
        wood = _log_frame(parts, pts, fx, fy, zmin, hgt, rf, LK0)
        base = wood["c"][2] - wood["Rl"] * LK0.get("hero_log_sink", 0.8)   # litter floor round the log's lower side
        wood["base"] = base
    trunk = None
    if LK0.get("hero_substrate") == "trunk":   # brackets: the back sits in the bark of a standing trunk [p]
        trunk = _trunk_frame(parts, zmin, cmu, LK0)
        fx, fy, rf, base = trunk["c"][0], trunk["c"][1], trunk["Rt"], trunk["base"]
    cone = None
    if LK0.get("hero_substrate") == "cone":   # cone species: the stems rise from a cone lying sunk in the litter [p]
        cone = _cone_frame(fx, fy, zmin, cmu, LK0)
        fx, fy, rf, base = cone["c"][0], cone["c"][1], 0.95 * cone["Rc"], cone["base"]
    _CONE[0] = cone
    _LUMPS[0] = ((plan or {}).get("look") or {}).get("hero_lumps", 0.0)
    _BODY_PTS[0] = pts
    # ---- ground: a fine grid near the mushroom, displaced
    n, size = 260, (((plan or {}).get("look") or {}).get("hero_ground_size", 9.0)) * hgt
    xs = np.linspace(-size / 2, size / 2, n) + fx
    ys = np.linspace(-size / 2, size / 2, n) + fy
    X, Y = np.meshgrid(xs, ys)
    Z = _ground_h(X, Y, fx, fy, rf, hgt, base)
    sc5_ = LK0.get("stem_cords") or []
    co_ = bpy.data.objects.get("stem_cords")
    if co_ and len(sc5_) > 4 and sc5_[4]:   # cords lie on the ground, out from the foot's mound [p]
        for sp_ in co_.data.splines:
            for p_ in sp_.points:
                gz_ = float(_ground_h(np.array([p_.co[0]]), np.array([p_.co[1]]), fx, fy, rf, hgt, base)[0])
                p_.co = (p_.co[0], p_.co[1], gz_ + 0.9 * co_.data.bevel_depth * p_.radius, 1.0)
        print("FMB hero cords on the ground: %d, first point %s, foot xy %.3f %.3f" % (
            len(co_.data.splines), tuple(round(c, 3) for c in co_.data.splines[0].points[0].co[:3]), fx, fy))
    for k_, o_ in parts.items():
        q_ = np.array([tuple(o_.matrix_world @ v.co) for v in o_.data.vertices])
        print("FMB hero part", k_, "z %.4f..%.4f x %.4f..%.4f y %.4f..%.4f" % (q_[:, 2].min(), q_[:, 2].max(), q_[:, 0].min(), q_[:, 0].max(), q_[:, 1].min(), q_[:, 1].max()))
    print("FMB hero foot xy %.4f %.4f; cam later" % (fx, fy))
    print("FMB hero ground: foot z %.4f..%.4f, ground at foot %.4f, rf %.4f, h %.4f" % (
        zmin, zmin + 0.1 * hgt, float(_ground_h(np.array([fx]), np.array([fy]), fx, fy, rf, hgt, base)[0]), rf, hgt))
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1)
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    m = bpy.data.materials.new("humus")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.25
    hg = ((plan or {}).get("texture") or {}).get("hero_ground") or {}
    md = hg.get("maps_dir")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if md and os.path.isdir(md):
        def tex(suffix, noncolor, scale, rot):
            f = next((os.path.join(md, x) for x in sorted(os.listdir(md)) if x.endswith(suffix)), None)
            if not f:
                return None
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (scale, scale, scale)
            mp.inputs["Rotation"].default_value = (0, 0, rot)
            nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            im = nt.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(f, check_existing=True)
            if noncolor:
                im.image.colorspace_settings.name = "Non-Color"
            im.interpolation = "Cubic"
            nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
            return im
        tile = hg.get("patch_cm", 5.0) * cmu
        mixn = nt.nodes.new("ShaderNodeTexNoise")       # two tilings blended by noise: no visible repeat
        mixn.inputs["Scale"].default_value = 1.5 / tile
        nt.links.new(tc.outputs["Object"], mixn.inputs["Vector"])
        cols, hs = [], []
        for sc_, rot in ((1 / tile, 0.0), (0.77 / tile, 1.1)):
            c = tex("_base_color.png", False, sc_, rot)
            h = tex("_height.png", True, sc_, rot)
            cols.append(c)
            hs.append(h)
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        nt.links.new(mixn.outputs["Fac"], mc.inputs["Factor"])
        nt.links.new(cols[0].outputs["Color"], mc.inputs[6])
        nt.links.new(cols[1].outputs["Color"], mc.inputs[7])
        tint = nt.nodes.new("ShaderNodeMix")             # humus brown, damp: the photo's pale speckle read as gravel [p]
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        gt_ = ((plan or {}).get("look") or {}).get("hero_ground_tint", ["#9A7452", 0.7])   # dung: darker, browner [p]
        tint.inputs["Factor"].default_value = gt_[1]
        nt.links.new(mc.outputs[2], tint.inputs[6])
        tint.inputs[7].default_value = tuple(fc.hexc(gt_[0])) + (1,)
        nt.links.new(tint.outputs[2], bs.inputs["Base Color"])
        mh = nt.nodes.new("ShaderNodeMix")
        nt.links.new(mixn.outputs["Fac"], mh.inputs["Factor"])
        nt.links.new(hs[0].outputs["Color"], mh.inputs[2])
        nt.links.new(hs[1].outputs["Color"], mh.inputs[3])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.8
        bp.inputs["Distance"].default_value = 0.25 * cmu
        nt.links.new(mh.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        bs.inputs["Roughness"].default_value = 0.9
        gw = ((plan or {}).get("look") or {}).get("hero_ground_wet")
        if gw:   # [wet roughness, share]: glossy wet patches on the dung (round 2 dung realism) [p]
            wn_ = nt.nodes.new("ShaderNodeTexNoise")
            wn_.inputs["Scale"].default_value = 0.6 / tile
            wn_.inputs["Detail"].default_value = 4.0
            nt.links.new(tc.outputs["Object"], wn_.inputs["Vector"])
            wr_ = nt.nodes.new("ShaderNodeMapRange")
            wr_.inputs["From Min"].default_value, wr_.inputs["From Max"].default_value = 0.5 - gw[1] * 0.3, 0.55 - gw[1] * 0.3
            wr_.inputs["To Min"].default_value, wr_.inputs["To Max"].default_value = gw[0], 0.9
            nt.links.new(wn_.outputs["Fac"], wr_.inputs["Value"])
            nt.links.new(wr_.outputs["Result"], bs.inputs["Roughness"])
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.0 / cmu
        nz.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = tuple(fc.hexc("#21180F")) + (1,)
        cr.color_ramp.elements[1].color = tuple(fc.hexc("#5E4630")) + (1,)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        bs.inputs["Roughness"].default_value = 0.9
    _mesh_obj("ground", verts, faces, m)
    rr = random.Random(7)
    # ---- fallen leaves: curled ovals 1.5-4.5 cm, a few tucked against the foot, none in front of the stem [p]
    leaf_m = _random_mat("leaf", ["#2A1C10", "#5A4A2A", "#3E2A18", "#7A6A3A", "#55381F", "#8A5A2E", "#4A3220",
                                  "#6E5E44", "#85603A", "#3A2E1E"], 0.8, bump=0.6)   # wider hue spread [p]
    LK = (plan or {}).get("look", {})
    dung = LK.get("hero_substrate") == "dung"            # dung species: no leaves or grass; dung props below [p]
    # hero_dung_leaves (grey inkcap round 1; off by default): fallen leaves on a dung bed too (S5 "mixed dung, rotten
    # straw or vegetable refuse"; R1 dark mixed debris) [p]
    for k in range(LK.get("hero_dung_leaves", 0) if dung else LK.get("hero_leaves", 160)):
        tuck = k < 9
        a_ = rr.uniform(0, 2 * math.pi)
        if tuck:
            a_ = rr.uniform(-0.35, math.pi + 0.35)    # behind and beside the foot: the camera side (-y) stays clear
            d_ = rf * rr.uniform(1.3, 2.0)
        else:
            d_ = rf * 2.2 + rr.expovariate(1 / (0.9 * hgt))
        if LK.get("hero_leaf_reach"):   # [min, mean extra] x height: litter spread out past a hero log, where the
            # camera sees the floor (enoki 30 Oct: near the foot every leaf lay hidden under the log); off by default [p]
            d_ = LK["hero_leaf_reach"][0] * hgt + rr.expovariate(1 / (LK["hero_leaf_reach"][1] * hgt))
            if len(LK["hero_leaf_reach"]) > 2:   # 3rd value: half-angle (rad) of a wedge behind the find (+y), the
                # only floor a long hero lens sees past a log [p]
                a_ = math.pi / 2 + rr.uniform(-1, 1) * LK["hero_leaf_reach"][2]
        if trunk:   # litter heaped against the trunk foot, thinning outward [p]
            d_ = rf * rr.uniform(1.06, 1.14) + rr.expovariate(1 / (0.3 * rf))
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        if not tuck and abs(cx - fx) < 0.35 * hgt and cy < fy and d_ < 1.5 * hgt:
            continue                                                       # keep the view of the base open
        if _in_cone(cx, cy):
            continue
        L_ = (rr.uniform(1.2, 2.4) if tuck else rr.uniform(1.5, 4.5)) * cmu
        W_ = L_ * rr.uniform(0.38, 0.6)
        curl, twist = rr.uniform(-0.25, 0.6), rr.uniform(-0.3, 0.3)
        nu, nv = 9, 5
        vs = []
        for i in range(nu):
            u = i / (nu - 1) * 2 - 1
            half = W_ / 2 * math.sqrt(max(1 - u * u, 0.0)) * (1 - 0.25 * u)
            for j in range(nv):
                v = (j / (nv - 1) * 2 - 1) * max(half, 1e-5)
                z = (curl * (v * v) / (W_ / 2) + twist * u * v / L_ * 4 * cmu + 0.06 * L_ * u * u
                     + 0.04 * W_ * abs(v) / (W_ / 2) + 0.03 * W_ * math.sin(5 * u + k))   # midrib fold + crinkle
                vs.append((u * L_ / 2, v, z))
        fs = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
        ob = _mesh_obj(f"leaf{k}", vs, fs, leaf_m)
        so = ob.modifiers.new("thick", "SOLIDIFY")          # leaves have thickness, not paper cut-outs [p]
        so.thickness = 0.02 * cmu
        gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
        rot = rr.uniform(0, 2 * math.pi) if not tuck else a_ + rr.uniform(-0.6, 0.6)
        ob.location = (cx, cy, gz_ + 0.15 * cmu)
        tilt = rr.uniform(-0.18, 0.18) if not tuck else rr.uniform(0.25, 0.55)   # tucked leaves lean on the foot
        ob.rotation_euler = (rr.uniform(-0.12, 0.12), tilt, rot)
    # ---- grass blades (R1/R2 grow among grass), behind and beside the mushroom, out of the front view [p]
    # grassland species (hero_grass, e.g. the shaggy ink cap: R1-R3 stand in grass): a dense sward all round, tall
    # blades, a few thin ones crossing in front of the stem's sides but none over the foot [p]
    sward = LK.get("hero_grass")
    grass_m = _random_mat("grass", ["#2F4A18", "#3F5E1E", "#58702C", "#6E8A34", "#8C9A50", "#A9A06A"] if sward else
                          ["#3F5422", "#58702C", "#7A8A3E", "#A9A06A"], 0.6)
    for k in range(0 if (dung or wood or trunk or cone) else (sward or LK.get("hero_blades", 70))):
        if sward:
            a_ = rr.uniform(0, 2 * math.pi)
            d_ = rf * 1.6 + rr.expovariate(1 / (0.7 * hgt))
        else:
            a_ = rr.uniform(0.15, math.pi - 0.15)           # behind (+y) half
            d_ = rf * 2.5 + rr.uniform(0, 2.2 * hgt)
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        if sward and cy < fy and abs(cx - fx) < 0.22 * hgt and d_ < 1.2 * hgt:
            continue                                                    # keep the stem and foot in view
        gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
        Lg, Wg = (rr.uniform(3, 13) if sward else rr.uniform(3, 9)) * cmu, rr.uniform(0.2, 0.45) * cmu
        lean, dirn = rr.uniform(0.2, 0.9), rr.uniform(0, 2 * math.pi)
        segs = 6
        vs = []
        for i in range(segs + 1):
            t = i / segs
            w = Wg * (1 - t) ** 0.8 / 2
            off = lean * Lg * t * t
            px, py = off * math.cos(dirn), off * math.sin(dirn)
            vs += [(px - w * math.sin(dirn), py + w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t)),
                   (px + w * math.sin(dirn), py - w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t))]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(segs)]
        ob = _mesh_obj(f"grass{k}", vs, fs, grass_m)
        ob.location = (cx, cy, gz_ - 0.1 * cmu)
    # far sward (hero_far, grassland heroes; shaggy ink cap realism round 1: the top of the frame read as a studio
    # void): taller blades and clover-like leaf pairs behind the mushroom out to ~8x its height, all blurred [p]
    for k in range(LK.get("hero_far", 0)):
        a_ = rr.uniform(0.1, math.pi - 0.1)
        d_ = rr.uniform(1.0, 8.0) * hgt
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
        Lg, Wg = rr.uniform(6, 22) * cmu, rr.uniform(0.25, 0.6) * cmu
        lean, dirn = rr.uniform(0.1, 0.7), rr.uniform(0, 2 * math.pi)
        vs = []
        for i in range(5):
            t = i / 4
            w = Wg * (1 - t) ** 0.8 / 2
            off = lean * Lg * t * t
            px, py = off * math.cos(dirn), off * math.sin(dirn)
            vs += [(px - w * math.sin(dirn), py + w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t)),
                   (px + w * math.sin(dirn), py - w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t))]
        ob = _mesh_obj(f"far{k}", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], grass_m)
        ob.location = (cx, cy, gz_ - 0.1 * cmu)
    # short turf (hero_turf): 1-3 cm blades packed round and over the foot, so the base sits down in the sward [p]
    turf_m = _random_mat("turf", LK.get("hero_turf_cols", ["#2A3F14", "#3B5520", "#55702C", "#6C7A3A", "#7E7446"]), 0.65)
    tcm = LK.get("hero_turf_cm", [0.8, 3.0])   # blade length range; moss under conifers: ~0.2-0.6 cm [p]
    nfoot = LK.get("hero_turf_foot", 0)   # extra tufts packed right round the foot, so it sits down in the moss
    # (questionable stropharia: R4's base is hidden in moss; tall finds spread hero_turf too thin at the foot) [p]
    for k in range(LK.get("hero_turf", 0) + nfoot):
        a_ = rr.uniform(0, 2 * math.pi)
        d_ = rf * rr.uniform(0.85, 2.6) if k < nfoot else rf * 0.9 + rr.expovariate(1 / (0.9 * hgt))
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        if _in_cone(cx, cy):
            continue
        gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
        Lg, Wg = rr.uniform(*tcm) * cmu, rr.uniform(0.15, 0.3) * cmu * min(1.0, tcm[1] / 3.0)
        lean, dirn = rr.uniform(0.3, 1.2), rr.uniform(0, 2 * math.pi)
        vs = []
        for i in range(5):
            t = i / 4
            w = Wg * (1 - t) ** 0.8 / 2
            off = lean * Lg * t * t
            px, py = off * math.cos(dirn), off * math.sin(dirn)
            vs += [(px - w * math.sin(dirn), py + w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t)),
                   (px + w * math.sin(dirn), py - w * math.cos(dirn), Lg * t * (1 - 0.3 * lean * t))]
        ob = _mesh_obj(f"turf{k}", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], turf_m)
        ob.location = (cx, cy, gz_ - 0.1 * cmu)
    if LK.get("hero_needles"):
        _needle_props(rr, fx, fy, rf, hgt, base, cmu, LK)
    if LK.get("hero_moss_shoots"):
        _moss_shoots(rr, fx, fy, rf, hgt, base, cmu, LK)
    if LK.get("hero_twigs"):
        _twig_props(rr, fx, fy, rf, hgt, base, cmu, LK)
    gcl_ = LK.get("hero_ground_cluster")
    if gcl_ and not (dung or wood or trunk or cone):
        # hero_ground_cluster [[dx, dy (x hero height; +y = behind), scale, lean rad, lean dir rad, extra sink x height]]
        # (dark honey fungus, 30 Oct 2026: R1 / R3 show tufts of fruit bodies from one base on a forest floor): linked
        # copies of the hero stood on the ground beside / behind it, each tilted about its own foot and sunk a little
        # deeper, so feet crowd together and caps splay; off by default [p]
        from mathutils import Matrix
        f0_ = Vector((fx, fy, zmin))
        for k, sl_ in enumerate(gcl_):
            dx_, dy_, s_ = sl_[:3]
            ln_, ld_ = (sl_[3], sl_[4]) if len(sl_) >= 5 else (0.0, 0.0)
            sk_ = sl_[5] if len(sl_) >= 6 else 0.03
            cx, cy = fx + dx_ * hgt, fy + dy_ * hgt
            gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
            zf_ = gz_ - (LK.get("hero_sink", 0.02) + sk_) * hgt * s_
            ax_ = (-math.sin(ld_), math.cos(ld_), 0.0)            # tilt toward direction ld_ (0 = +x)
            Mx = (Matrix.Translation((cx, cy, zf_)) @ Matrix.Rotation(ln_, 4, ax_)
                  @ Matrix.Rotation(rr.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s_, 4) @ Matrix.Translation(-f0_))
            for o in parts.values():
                cp = o.copy()
                sc.collection.objects.link(cp)
                cp.matrix_world = Mx @ o.matrix_world
    if dung:
        _dung_props(sc, parts, rr, fx, fy, rf, hgt, base, cmu, LK)
    if wood:
        _wood_props(sc, parts, rr, wood, hgt, cmu, LK, plan)
    if trunk:
        _trunk_props(sc, parts, rr, trunk, hgt, cmu, LK, plan)
    if cone:
        _cone_props(sc, parts, rr, cone, hgt, cmu, LK, plan)
    if LK.get("hero_substrate") == "chips":
        _chip_props(sc, parts, rr, fx, fy, rf, hgt, base, cmu, LK, plan)
    # camera ray backdrop: blurred mottled forest (lighting keeps the sky-over-litter world)
    nt = sc.world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    lp = nt.nodes.new("ShaderNodeLightPath")
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 3.0
    wn.inputs["Detail"].default_value = 3.0
    wr = nt.nodes.new("ShaderNodeValToRGB")
    bgc = LK.get("hero_bg", ["#1E2616", "#5A5A3A"])          # backdrop mottle, dark -> light [p]
    wr.color_ramp.elements[0].color = tuple(fc.hexc(bgc[0])) + (1,)
    wr.color_ramp.elements[1].color = tuple(fc.hexc(bgc[1])) + (1,)
    nt.links.new(wn.outputs["Fac"], wr.inputs["Fac"])
    bg2 = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(wr.outputs["Color"], bg2.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0])
    nt.links.new(bg.outputs[0], ms.inputs[1])
    nt.links.new(bg2.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs[0])
    # perspective camera, shallow focus (framed on the part above the ground line when hero_sink buries the foot)
    vis = pts[pts[:, 2] > base - 0.02 * hgt] if LK.get("hero_sink") else pts
    lo, hi = vis.min(0), vis.max(0)
    ctr = Vector(((lo + hi) / 2).tolist())
    cam = sc.camera
    cam.data.type = "PERSP"
    cam.data.lens = 70
    size = float(max(hi - lo)) * LK.get("hero_frame", 1.3)   # round 2 dung: wider, so 40-100 heads fit [p]
    dist = (size / 2) / math.tan(math.atan(18 / 70))
    p = math.radians(LK.get("hero_pitch", HERO_PITCH + 6))  # horizon just out of frame: no hard ground edge [p]
    fwd = Vector((0, math.cos(p), -math.sin(p)))
    cam.location = ctr - dist * fwd
    cam.rotation_euler = (math.radians(90) - p, 0, 0)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = LK.get("hero_fstop", 0.6)   # ~f/8 at true scale (1 unit = cm_per_unit cm); bigger finds
    # (Pacific golden chanterelle, 10.9 cm per unit) blur their own cap at 0.6, so hero_fstop raises it [p]
    sc.render.film_transparent = False
    sc.view_settings.exposure = LK.get("hero_expo", 0.0)    # brighter, sunlit grassland hero [p]
    for k_, v_ in (("use_raytracing", True), ("use_fast_gi", True), ("fast_gi_distance", 0.05)):
        try:   # raytraced contact shading under the cap and at the foot [p]
            setattr(sc.eevee, k_, v_)
        except (AttributeError, TypeError):
            pass
    return cam


def _moss_shoots(rr, fx, fy, rf, hgt, base, cmu, LK):
    """hero_moss_shoots [count, foot count, min cm, max cm]: feathery moss shoots (a thin ascending stem with paired
    leaflets that shorten toward the tip), packed round the foot and spread over the floor, so the base sits in a moss
    carpet, not a lawn (turf blades read as grass: questionable stropharia, littlefoot; bay bolete R1 grows in moss and
    needles). Colours: hero_turf_cols. Built as a few merged meshes. Sizes and counts are drawing choices [p]."""
    n_all, nfoot, lmin, lmax = LK["hero_moss_shoots"]
    mat = _random_mat("moss", LK.get("hero_turf_cols", ["#192705", "#3B4F14", "#678043"]), 0.7, bump=0.3)
    groups = 24
    G = [([], []) for _ in range(groups)]
    for k in range(int(n_all) + int(nfoot)):
        a_ = rr.uniform(0, 2 * math.pi)
        d_ = rf * rr.uniform(0.8, 2.2) if k < nfoot else rf * 0.9 + rr.expovariate(1 / (0.9 * hgt))
        bx, by = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        if _in_cone(bx, by):
            continue
        bz = float(_ground_h(np.array([bx]), np.array([by]), fx, fy, rf, hgt, base)[0]) - 0.05 * cmu
        L = rr.uniform(lmin, lmax) * cmu
        phi = rr.uniform(0.35, 1.15)                     # lean from vertical: ascending to creeping
        dirn = rr.uniform(0, 2 * math.pi)
        if k < nfoot and rr.random() < 0.6:              # foot shoots lean in on the stem
            dirn = math.atan2(fy - by, fx - bx) + rr.uniform(-0.6, 0.6)
        fwd = np.array([math.cos(dirn) * math.sin(phi), math.sin(dirn) * math.sin(phi), math.cos(phi)])
        side = np.array([-math.sin(dirn), math.cos(dirn), 0.0])
        droop = rr.uniform(0.1, 0.35)
        V, F = G[k % groups]
        o = len(V)
        pts = []
        for i in range(6):
            t = i / 5
            p = np.array([bx, by, bz]) + fwd * L * t - np.array([0, 0, droop * L * t * t])
            pts.append(p)
        w = 0.018 * cmu
        for p in pts:
            V += [tuple(p - side * w), tuple(p + side * w)]
        for i in range(5):
            F.append((o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2))
        for i in range(1, 6):
            t = i / 5.5
            p = pts[0] + (pts[-1] - pts[0]) * t
            ll = L * 0.3 * (1 - 0.75 * t) * rr.uniform(0.8, 1.2)
            for sg in (-1, 1):
                q = len(V)
                tip = p + side * sg * ll * 0.85 + fwd * ll * 0.45 - np.array([0, 0, 0.1 * ll])
                lw = 0.05 * cmu * (1 - 0.5 * t)
                V += [tuple(p - fwd * lw), tuple(p + fwd * lw), tuple(tip)]
                F.append((q, q + 1, q + 2))
    for g, (V, F) in enumerate(G):
        if V:
            _mesh_obj(f"moss{g}", V, F, mat)


def _twig_props(rr, fx, fy, rf, hgt, base, cmu, LK):
    """hero_twigs [count, min cm, max cm, radius cm, reach x height] (noble polypore 30 Oct: R1 / R4 conifer duff with
    fallen twigs; S1 "often swallows small twigs", so twigs may run on into the body): bent, tapering bark-brown twigs
    with a side branch now and then, lying on the litter and following the ground; colours hero_twig_cols. One curve
    object, so thousands stay cheap. Off by default; counts and sizes [p]."""
    cnt, lmin, lmax, rcm, reach = LK["hero_twigs"]
    cus = []
    for g in range(4):   # four objects: Object Info random gives each its own tone
        cu = bpy.data.curves.new(f"twigs{g}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution = rcm * cmu, 1
        cu.use_fill_caps = True
        cus.append(cu)

    def gz(x, y):
        return float(_ground_h(np.array([x]), np.array([y]), fx, fy, rf, hgt, base)[0])

    def twig(x0, y0, ang, L_, r0, cu):
        sp = cu.splines.new("POLY")
        n_ = 8
        sp.points.add(n_ - 1)
        ph, amp = rr.uniform(0, 6.28), rr.uniform(0.03, 0.08) * L_
        pts = []
        for i in range(n_):
            t = i / (n_ - 1)
            w_ = amp * math.sin(2.2 * t * math.pi + ph)
            x = x0 + L_ * t * math.cos(ang) - w_ * math.sin(ang)
            y = y0 + L_ * t * math.sin(ang) + w_ * math.cos(ang)
            rad_ = r0 * (1 - 0.55 * t)
            sp.points[i].co = (x, y, gz(x, y) + 0.8 * rad_ * cu.bevel_depth, 1.0)
            sp.points[i].radius = rad_
            pts.append((x, y))
        return pts
    for k in range(int(cnt)):
        a_ = rr.uniform(0, 2 * math.pi)
        d_ = rf * 1.05 + rr.expovariate(1 / (reach * hgt))
        L_ = rr.uniform(lmin, lmax) * cmu
        r0 = rr.uniform(0.6, 1.3)
        cu = cus[k % 4]
        pts = twig(fx + d_ * math.cos(a_), fy + d_ * math.sin(a_), rr.uniform(0, 2 * math.pi), L_, r0, cu)
        if rr.random() < 0.35:   # a side branch from the middle
            j = rr.randint(2, 4)
            twig(pts[j][0], pts[j][1], rr.uniform(0, 2 * math.pi), L_ * rr.uniform(0.25, 0.5), r0 * 0.55, cu)
    nm = _random_mat("twig", LK.get("hero_twig_cols", ["#2E2219", "#4A3828", "#5C4A38", "#6F5F4E"]), 0.85, bump=0.4)
    for g, cu in enumerate(cus):
        ob = bpy.data.objects.new(f"twigs{g}", cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(nm)
    print("FMB hero twigs: %d (+ side branches)" % sum(len(c.splines) for c in cus))


def _needle_props(rr, fx, fy, rf, hgt, base, cmu, LK):
    """Conifer needle litter (Pacific golden chanterelle, 30 Oct: R1 grows in needle litter under conifers; Luke's
    hero rule: the right substrate, base sunk in litter). hero_needles [count, min cm, max cm, width cm]: flat, slightly
    bowed needles lying in crossing layers, denser toward the foot, a ring leaning on the mound round the foot, none
    through the stem; colours hero_needle_cols (sampled from the profile's own litter photo). Drawing choices [p]."""
    cnt, lmin, lmax, wcm = LK["hero_needles"]
    nm = _random_mat("needle", LK.get("hero_needle_cols", ["#5E4634", "#7A5C44", "#A18971", "#C2AD91"]), 0.7, bump=0.3)

    def gz(x, y):
        return float(_ground_h(np.array([x]), np.array([y]), fx, fy, rf, hgt, base)[0])
    rc = rf   # keep-out radius round the body; hero_needle_clear [share of height above the ground line]: the widest
    # body section below that height (a sunk ball is far wider at the ground than its foot patch; pogie r1 realism:
    # needles cut through the ball). Off by default [p]
    if LK.get("hero_needle_clear"):
        bp_ = _BODY_PTS[0]
        sel_ = bp_[:, 2] < base + LK["hero_needle_clear"] * hgt
        if sel_.any():
            rc = max(rf, float(np.hypot(bp_[sel_, 0] - fx, bp_[sel_, 1] - fy).max()))
    tip_, thk_ = LK.get("hero_needle_tip", 0.55), LK.get("hero_needle_thick", 0.45)   # tip taper, thickness / width [p]
    for k in range(int(cnt)):
        lean_ = k < cnt * LK.get("hero_needle_lean", 0.06)       # leaning on the soil collar round the foot (share [p])
        a_ = rr.uniform(0, 2 * math.pi)
        # hero_needle_reach: mean spread of the flat needles in find heights (default 1.1 = unchanged); a wide, low find
        # (blue knight, 12 cm cap) left the hero's back ground bare = a flat smeared plane (Luke's hero rule) [p]
        d_ = (rc * rr.uniform(1.25, 1.9) * rf / rc + (rc - rf) * 1.02 if lean_
              else rf * 1.3 + rr.expovariate(1 / (LK.get("hero_needle_reach", 1.1) * hgt)))
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        L_ = rr.uniform(lmin, lmax) * cmu
        W_ = wcm * cmu * rr.uniform(0.8, 1.2)
        T_ = W_ * thk_
        bow = rr.uniform(-0.06, 0.12) * L_
        nu = 7
        vs = []
        for i in range(nu):
            u = i / (nu - 1) * 2 - 1
            w = W_ / 2 * (1 - tip_ * abs(u) ** 3)               # pointed tips
            z = bow * (1 - u * u)
            vs += [(u * L_ / 2, -w, z), (u * L_ / 2, w, z), (u * L_ / 2, w, z + T_), (u * L_ / 2, -w, z + T_)]
        fs = []
        for i in range(nu - 1):
            b0, b1 = 4 * i, 4 * (i + 1)
            fs += [(b0 + j, b0 + (j + 1) % 4, b1 + (j + 1) % 4, b1 + j) for j in range(4)]
        fs += [(0, 3, 2, 1), (4 * (nu - 1), 4 * (nu - 1) + 1, 4 * (nu - 1) + 2, 4 * (nu - 1) + 3)]
        if _in_cone(cx, cy):
            continue
        ob = _mesh_obj(f"needle{k}", vs, fs, nm)
        if lean_:   # pointing out from the foot, inner end lifted onto the collar
            rot, tilt = a_ + rr.uniform(-0.5, 0.5), rr.uniform(0.15, 0.4)
            if rc > rf:   # wide sunk body: the inner end rests against its ground section, never inside it [p]
                d2_ = rc * 1.02 + 0.5 * L_ * math.cos(tilt)
                cx, cy = fx + d2_ * math.cos(a_), fy + d2_ * math.sin(a_)
                rot = a_ + rr.uniform(-0.2, 0.2)
            ob.location = (cx, cy, gz(cx, cy) + 0.05 * cmu)
            ob.rotation_euler = (rr.uniform(-0.1, 0.1), tilt, rot)
            continue
        # lying flat on the litter, following the ground slope along the needle
        rot = rr.uniform(0, 2 * math.pi)
        ex, ey = math.cos(rot) * L_ / 2, math.sin(rot) * L_ / 2
        ts_ = (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1) if rc > rf else (-1, -0.5, 0, 0.5, 1)
        if min(math.hypot(cx + t * ex - fx, cy + t * ey - fy) for t in ts_) < (rc * 1.04 if rc > rf else rf * 1.15):
            continue                                               # never through the stem
        za, zb = gz(cx - ex, cy - ey), gz(cx + ex, cy + ey)
        ob.location = (cx, cy, (za + zb) / 2 + rr.uniform(0.0, 0.12) * cmu)
        ob.rotation_euler = (rr.uniform(-0.15, 0.15), -math.atan2(zb - za, L_), rot)


def _dung_props(sc, parts, rr, fx, fy, rf, hgt, base, cmu, LK):
    """Dung hero bed (dung cannon R1-R4: sporangiophores in groups on dung with grass fibres and a grey hyphal fuzz):
    undigested plant fibres lying on and half sunk in the dung, a short fuzz of fine hyphae, and hero_cluster more
    copies of the model (scaled, tilted) behind and beside it. Sizes in real cm via cmu; all drawing choices [p]."""
    from mathutils import Matrix

    def gz(x, y):
        return float(_ground_h(np.array([x]), np.array([y]), fx, fy, rf, hgt, base)[0])
    fib_m = _random_mat("fibre", LK.get("hero_fibre_cols", ["#2E2418", "#4A3A26", "#5E4A30", "#3A2E1F", "#6E5A3C"]), 0.85, bump=0.6)
    fk = LK.get("hero_fibre_k", 1.0)                       # fibre thickness factor (round 1 dung: 1/3, thin dry fibres) [p]
    flat = LK.get("hero_fibre_flat")
    if flat:   # round 2 (dung realism: neat beige dowels): flat, split-looking straw with lengthwise striations [p]
        nt_ = fib_m.node_tree
        bs_ = nt_.nodes["Principled BSDF"]
        tco = nt_.nodes.new("ShaderNodeTexCoord")
        wv = nt_.nodes.new("ShaderNodeTexWave")
        wv.wave_type, wv.bands_direction = "BANDS", "Y"
        wv.inputs["Scale"].default_value = 1.0 / (0.004 * cmu)
        wv.inputs["Distortion"].default_value = 3.0
        wv.inputs["Detail"].default_value = 4.0
        nt_.links.new(tco.outputs["Object"], wv.inputs["Vector"])
        bp_ = nt_.nodes.new("ShaderNodeBump")
        bp_.inputs["Strength"].default_value = 0.5
        nt_.links.new(wv.outputs["Fac"], bp_.inputs["Height"])
        nt_.links.new(bp_.outputs["Normal"], bs_.inputs["Normal"])
        dn = nt_.nodes.new("ShaderNodeTexNoise")              # dark dirt blotches
        dn.inputs["Scale"].default_value = 1.0 / (0.05 * cmu)
        nt_.links.new(tco.outputs["Object"], dn.inputs["Vector"])
        dr = nt_.nodes.new("ShaderNodeMapRange")
        dr.inputs["From Min"].default_value, dr.inputs["From Max"].default_value = 0.45, 0.7
        dr.inputs["To Min"].default_value, dr.inputs["To Max"].default_value = 1.0, 0.35
        nt_.links.new(dn.outputs["Fac"], dr.inputs["Value"])
        mm = nt_.nodes.new("ShaderNodeMix")
        mm.data_type, mm.blend_type = "RGBA", "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        src = bs_.inputs["Base Color"].links[0].from_socket
        nt_.links.new(src, mm.inputs[6])
        nt_.links.new(dr.outputs["Result"], mm.inputs[7])
        nt_.links.new(mm.outputs[2], bs_.inputs["Base Color"])
    for k in range(LK.get("hero_fibres", 14)):
        a_ = rr.uniform(0, 2 * math.pi)
        d_ = rf * 3 + rr.uniform(0.05, 1.6) * hgt
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        if cy < fy and abs(cx - fx) < 0.25 * hgt:
            continue                                            # keep the view of the stalk and its base open
        Lf, rad_ = rr.uniform(0.25, 1.4) * cmu, rr.uniform(0.008, 0.03) * cmu * fk
        dirn, bow = rr.uniform(0, 2 * math.pi), (rr.choice((-1, 1)) * rr.uniform(0.13, 0.27) if flat else rr.uniform(-0.15, 0.15))
        tp0, tp1 = (rr.uniform(0.6, 1.2), rr.uniform(0.6, 1.2)) if flat else (1.0, 1.0)   # random taper end to end
        sink = rr.uniform(0.6, 1.2) if flat else 0.0           # flat straw: about half buried
        nu, nv = (16, 10) if flat else (10, 8)
        vs = []
        for i in range(nu):
            t = i / (nu - 1) - 0.5
            px, py = t * Lf * math.cos(dirn), t * Lf * math.sin(dirn)
            ox, oy = -math.sin(dirn) * bow * Lf * (0.25 - t * t), math.cos(dirn) * bow * Lf * (0.25 - t * t)
            zc = gz(cx + px + ox, cy + py + oy) + rad_ * (rr.uniform(-0.6, 0.2) if not flat else -sink * 0.4 + 0.15 * math.sin(9 * t + k))
            r_ = rad_ * (0.85 + 0.15 * math.cos(7 * t + k)) * (tp0 + (tp1 - tp0) * (t + 0.5))
            for j in range(nv):
                ph_ = 2 * math.pi * j / nv
                vs.append((px + ox - math.sin(dirn) * r_ * math.cos(ph_) * (1.6 if flat else 1.0),
                           py + oy + math.cos(dirn) * r_ * math.cos(ph_) * (1.6 if flat else 1.0),
                           zc + (0.18 if flat else 0.45) * r_ * math.sin(ph_)))   # flattened, like chewed grass
        fs = [(i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv)]
        # local frame: x along the fibre, so the striation texture (object coords) runs lengthwise
        cd, sd_ = math.cos(-dirn), math.sin(-dirn)
        vs = [(x_ * cd - y_ * sd_, x_ * sd_ + y_ * cd, z_) for x_, y_, z_ in vs]
        ob_ = _mesh_obj(f"fibre{k}", vs, fs, fib_m)
        ob_.location, ob_.rotation_euler = (cx, cy, 0.0), (0.0, 0.0, dirn)
    spread = LK.get("hero_cluster_spread", 0.7)
    clumps = LK.get("hero_clumps")
    cents = [(fx, fy)]
    if clumps:
        for _ in range(int(clumps[0]) - 1):
            a_ = rr.uniform(0.05, math.pi - 0.05)
            d_ = rr.uniform(0.5, spread) * hgt
            cents.append((fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)))
    fuzz_m = _random_mat("fuzz", LK.get("hero_fuzz_cols", ["#5E5A55", "#7E7A74", "#A29E96"]), 0.7)
    fw, fl, fc_, fb = (LK.get("hero_fuzz_w", 1.0), LK.get("hero_fuzz_len", [0.004, 0.016]), LK.get("hero_fuzz_curl", 0.0),
                       LK.get("hero_fuzz_bare", 0.0))     # width factor, length range (cm), curl, share of bare dung [p]
    vs, fs = [], []
    nseg = 6 if fc_ else 3
    for k in range(LK.get("hero_fuzz", 6000)):            # hyphal fuzz: short fine hairs, thin ribbons [p]
        d_ = rf * 1.5 + rr.expovariate(1 / (0.8 * hgt))
        a_ = rr.uniform(0, 2 * math.pi)
        c0 = cents[k % len(cents)] if clumps else (fx, fy)   # felt under every clump, not only the hero [p]
        cx, cy = c0[0] + d_ * math.cos(a_), c0[1] + d_ * math.sin(a_)
        if fb and fc.vnoise3(np.array([[cx, cy, 0.0]]), 3.0, 66)[0] < fb:
            continue                                         # bare wet dung patches between the felt [p]
        z0 = gz(cx, cy)
        Lh, w = rr.uniform(*fl) * cmu, 0.0004 * cmu * fw
        dirn, lean = rr.uniform(0, 2 * math.pi), rr.uniform(0.2, 1.2)
        ph_, fr_ = rr.uniform(0, 6.28), rr.uniform(2.0, 5.0)
        b = len(vs)
        for i in range(nseg + 1):
            t = i / nseg
            off = lean * Lh * t * t
            wx, wy = (fc_ * Lh * 0.3 * math.sin(fr_ * t * 3.14 + ph_), fc_ * Lh * 0.3 * math.cos(fr_ * t * 2.6 + ph_)) if fc_ else (0, 0)
            px, py = cx + off * math.cos(dirn) + wx, cy + off * math.sin(dirn) + wy
            zt = z0 + Lh * t * (1 - 0.5 * fc_ * t)        # curly hairs mat down toward the felt
            vs += [(px - w * math.sin(dirn), py + w * math.cos(dirn), zt), (px + w * math.sin(dirn), py - w * math.cos(dirn), zt)]
        fs += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(nseg)]
    _mesh_obj("fuzz", vs, fs, fuzz_m)
    # more sporangiophores (R1-R4 show groups): linked copies, scaled 0.55-1.0, tilted, behind and beside the hero
    # round 1 (dung cannon realism: 7 big crossing stalks read as chopsticks): hero_cluster_spread spreads them over
    # the dung out to that many model heights, hero_cluster_tilt keeps them near-upright, and a minimum spacing
    # (hero_cluster_gap x height) means no two cross; hero_cluster_scale sets the size range [p]
    pivot = Matrix.Translation((fx, fy, base))
    spread, tilt = LK.get("hero_cluster_spread", 0.7), LK.get("hero_cluster_tilt", 0.3)
    gap, sr = LK.get("hero_cluster_gap", 0.0), LK.get("hero_cluster_scale", [0.55, 1.0])
    placed = [(fx, fy)]
    # round 2 (dung realism: evenly spread pins): hero_clumps [n, radius x height] groups the copies round n clump
    # centres (one at the hero), and hero_cluster_sink sinks each copy up to that share of the model height into the
    # dung/felt, so the visible stalks differ in length. Keep it small enough that every visible stalk stays inside
    # the sourced stalk : vesicle range (dung cannon: stalk below the vesicle ~5.4 vesicle widths; sink 0.38 keeps >= ~2.7, S1/S2 >= 2.5) [p]
    sink_k = LK.get("hero_cluster_sink", 0.0)
    seats = [(fx, fy, 1.0)]
    for k in range(LK.get("hero_cluster", 0)):
        for _try in range(40):
            if clumps:
                c0 = cents[k % len(cents)]
                cx, cy = c0[0] + rr.gauss(0, clumps[1] * hgt), c0[1] + rr.gauss(0, clumps[1] * hgt)
                if cy < fy - 0.1 * hgt and abs(cx - fx) < 0.35 * hgt:
                    continue                                        # keep the hero's stalk in view
            else:
                a_ = rr.uniform(0.1, math.pi - 0.1) if k % 3 else rr.uniform(-0.6, 0.6) + (0 if k % 2 else math.pi)
                d_ = (rr.uniform(0.12, spread) if k % 3 else rr.uniform(0.3, spread)) * hgt   # beside ones clear the hero
                cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
            if not gap or all(math.hypot(cx - px_, cy - py_) >= gap * hgt for px_, py_ in placed):
                break
        else:
            continue
        placed.append((cx, cy))
        s_ = rr.uniform(*sr)
        seats.append((cx, cy, s_))
        sk_ = rr.uniform(0.0, sink_k) * hgt * s_
        T = (Matrix.Translation((cx, cy, gz(cx, cy) - 0.03 * hgt - sk_)) @ Matrix.Rotation(rr.uniform(-tilt, tilt), 4, "X")
             @ Matrix.Rotation(rr.uniform(-tilt, tilt), 4, "Y") @ Matrix.Rotation(rr.uniform(0, 6.28), 4, "Z")
             @ Matrix.Scale(s_, 4) @ pivot.inverted())
        for o in parts.values():
            c = o.copy()
            sc.collection.objects.link(c)
            c.matrix_world = T @ o.matrix_world
    cr_ = LK.get("hero_crumbs")
    if cr_:
        # hero_crumbs [per find, min cm, max cm, reach x foot radius, (scatter count)] + hero_crumb_cols (bird's nest, 31
        # Oct 2026: R1 nests stand in crumbly manured soil; a flat textured plane reads as the find floating on it):
        # lumpy soil clods heaped round every find's foot (hero and copies) and scattered over the bed, half sunk, one
        # merged mesh with per-clod colours [p]; off by default
        ccol = [fc.hexc(h_) for h_ in LK.get("hero_crumb_cols", ["#2A2019", "#3A2C22", "#1E1712", "#4A3A2C"])]
        vs, fs, cs = [], [], []
        ico = bpy.data.meshes.new("_ico")
        import bmesh
        bm_ = bmesh.new()
        bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=1.0)
        bm_.to_mesh(ico)
        bm_.free()
        iv = np.array([tuple(v.co) for v in ico.vertices])
        ifc = [tuple(p_.vertices) for p_ in ico.polygons]
        bpy.data.meshes.remove(ico)
        jobs_ = [(sx, sy, ss, int(cr_[0])) for sx, sy, ss in seats]
        if len(cr_) > 4:
            jobs_.append((fx, fy, None, int(cr_[4])))
        for sx, sy, ss, nn in jobs_:
            for _ in range(nn):
                if ss is None:   # scattered over the bed, not in the hero's line of sight to its foot
                    a_, d_ = rr.uniform(0, 2 * math.pi), rr.uniform(1.5 * rf, 2.5 * hgt)
                    if math.sin(a_) < 0 and abs(math.cos(a_)) * d_ < 0.4 * hgt:
                        continue
                    sz = rr.uniform(cr_[1], cr_[2]) * cmu
                else:
                    a_ = rr.uniform(0, 2 * math.pi)
                    d_ = rf * ss * rr.uniform(0.85, cr_[3])
                    sz = rr.uniform(cr_[1], cr_[2]) * cmu * (1.2 - 0.4 * (d_ / (rf * ss * cr_[3])))
                cx, cy = sx + d_ * math.cos(a_), sy + d_ * math.sin(a_)
                cz = gz(cx, cy) - 0.55 * sz   # mostly sunk: clods in the soil, not stones on it
                q_ = iv * np.array([1.0, rr.uniform(0.6, 1.0), rr.uniform(0.45, 0.8)])
                q_ = q_ * (1 + 0.75 * (fc.vnoise3(iv * 1.7 + rr.uniform(0, 50), 1.0, 71, octaves=3) - 0.5))[:, None]
                yaw = rr.uniform(0, 2 * math.pi)
                R2 = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
                b = len(vs)
                vs += list(q_ @ R2.T * sz + np.array([cx, cy, cz]))
                fs += [tuple(b + i_ for i_ in f_) for f_ in ifc]
                c0 = np.array(ccol[rr.randrange(len(ccol))]) * rr.uniform(0.8, 1.15)
                cs += [c0] * len(iv)
        if vs:
            _put_mesh("crumbs", np.array(vs), fs, np.array(cs), None, _attr_mat("crumb", 0.95, spec=0.15))


def _chip_props(sc, parts, rr, fx, fy, rf, hgt, base, cmu, LK, plan):
    """Wood-chip bed hero (wine cap: R1-R3 grow in wood chips; Luke: the correct substrate, never a flat smeared plane).
    hero_chips [count, max distance x height]: irregular slabs 1.2-5 cm long with thickness and grain, textured from the
    profile's chip photo (texture.hero_ground, photo colour kept: it shows the chips themselves), lying in layers on the
    displaced bed, a ring of them tilted against the foot so the stem base is sunk among them. Off unless the plan's look
    sets hero_substrate "chips". Sizes and counts are drawing choices [p]."""
    cnt, reach = LK.get("hero_chips", [520, 3.2])
    c0, c1 = LK.get("hero_chip_cm", [1.2, 5.0])                   # chip length range, cm [p]
    m = bpy.data.materials.new("chips")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Specular IOR Level"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    add = nt.nodes.new("ShaderNodeVectorMath")                 # each chip shows its own region of the photo
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], add.inputs[0])
    nt.links.new(oi.outputs["Location"], add.inputs[1])
    hg = ((plan or {}).get("texture") or {}).get("hero_ground") or {}
    md = hg.get("maps_dir")
    tile = hg.get("patch_cm", 8.0) * cmu
    gmap = nt.nodes.new("ShaderNodeMapping")                  # wood grain: noise stretched along each chip's length (x)
    gmap.inputs["Scale"].default_value = (0.4 / cmu, 9.0 / cmu, 9.0 / cmu)
    nt.links.new(tc.outputs["Object"], gmap.inputs["Vector"])
    nt.links.new(oi.outputs["Location"], gmap.inputs["Location"])
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1.0
    grain.inputs["Detail"].default_value = 6.0
    grain.inputs["Roughness"].default_value = 0.65
    nt.links.new(gmap.outputs["Vector"], grain.inputs["Vector"])
    hgt_s = None
    if md and os.path.isdir(md):
        def tex(suffix, noncolor):
            f = next((os.path.join(md, x) for x in sorted(os.listdir(md)) if x.endswith(suffix)), None)
            if not f:
                return None
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (1 / tile,) * 3
            nt.links.new(add.outputs[0], mp.inputs["Vector"])
            im = nt.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(f, check_existing=True)
            if noncolor:
                im.image.colorspace_settings.name = "Non-Color"
            im.projection = "BOX"
            im.projection_blend = 0.3
            nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
            return im
        hi_ = tex("_height.png", True)
        hgt_s = hi_.outputs["Color"] if hi_ else None
    # colour per chip from a palette sampled off the profile's own chip photos (hero_chip_hex; R1/R3 chip faces, weathered
    # grey to fresh pale wood and dark bark), photo used for relief only: its dark gaps on every chip read as foil [p]
    hexes = LK.get("hero_chip_hex", ["#4B4138", "#62564B", "#72665F", "#867B6E", "#958674", "#A79D8A", "#BDB6A5", "#C2B9A2"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, tuple(fc.hexc(hexes[0])) + (1,)
    els[1].position, els[1].color = 1.0, tuple(fc.hexc(hexes[-1])) + (1,)
    for i, h in enumerate(hexes[1:-1], 1):
        els.new(i / (len(hexes) - 1)).color = tuple(fc.hexc(h)) + (1,)
    nt.links.new(oi.outputs["Random"], cr.inputs["Fac"])
    gm = nt.nodes.new("ShaderNodeMapRange")
    gm.inputs["From Min"].default_value, gm.inputs["From Max"].default_value = 0.3, 0.7
    gm.inputs["To Min"].default_value, gm.inputs["To Max"].default_value = 0.7, 1.1
    nt.links.new(grain.outputs["Fac"], gm.inputs["Value"])
    mc = nt.nodes.new("ShaderNodeMix")
    mc.data_type, mc.blend_type = "RGBA", "MULTIPLY"
    mc.inputs["Factor"].default_value = 1.0
    nt.links.new(cr.outputs["Color"], mc.inputs[6])
    cv = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(gm.outputs["Result"], cv.inputs[i])
    nt.links.new(cv.outputs[0], mc.inputs[7])
    nt.links.new(mc.outputs[2], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.08 * cmu
    hsum = nt.nodes.new("ShaderNodeMath")
    hsum.operation = "ADD"
    nt.links.new(grain.outputs["Fac"], hsum.inputs[0])
    if hgt_s is not None:
        nt.links.new(hgt_s, hsum.inputs[1])
    nt.links.new(hsum.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nu, nv = 7, 3
    placed = 0
    for k in range(int(cnt)):
        ring = k < 22                                   # tilted against / round the foot: the base sits among chips
        a_ = rr.uniform(0, 2 * math.pi)
        d_ = rf * rr.uniform(1.25, 2.4) if ring else rf * 1.4 + rr.expovariate(1 / (0.45 * hgt))
        if d_ > reach * hgt:
            continue
        cx, cy = fx + d_ * math.cos(a_), fy + d_ * math.sin(a_)
        L_ = (rr.uniform(c0, 0.6 * c1) if ring else rr.uniform(c0, c1)) * cmu
        W_ = L_ * rr.uniform(0.15, 0.4)
        T_ = rr.uniform(0.1, 0.3) * cmu
        jag = [rr.uniform(-0.08, 0.08) for _ in range(nu * 2)]
        vs = []
        for i in range(nu):
            u = i / (nu - 1) * 2 - 1
            for j in range(nv):
                v = j / (nv - 1) * 2 - 1
                e = jag[i * 2 + (j > 1)] if j != 1 else 0.0
                w = W_ / 2 * (1 - 0.35 * abs(u) ** 3) * (1 + e)
                x = u * L_ / 2 * (1 + (0.12 * jag[j] if abs(u) == 1 else 0))
                vs.append((x, v * w, 0.02 * W_ * math.sin(2.1 * u + k)))
        fs = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
        ob = _mesh_obj(f"chip{k}", vs, fs, m)
        so = ob.modifiers.new("thick", "SOLIDIFY")
        so.thickness = T_
        so.offset = 0.0
        gz_ = float(_ground_h(np.array([cx]), np.array([cy]), fx, fy, rf, hgt, base)[0])
        stack = rr.uniform(0, 0.35) * cmu if not ring else 0.0
        ob.location = (cx, cy, gz_ + 0.5 * T_ + stack - 0.1 * cmu)
        if ring:   # long axis pointing at the foot, near end resting on the stem; low in front of the camera (-y) [p]
            tl = rr.uniform(0.08, 0.25) if math.sin(a_) < -0.4 else rr.uniform(0.25, 0.7)
            dc = rf * 1.12 + 0.5 * L_ * math.cos(tl)
            ob.rotation_euler = (rr.uniform(-0.3, 0.3), -tl, a_ + math.pi + rr.uniform(-0.25, 0.25))
            gz_ = float(_ground_h(np.array([fx + dc * math.cos(a_)]), np.array([fy + dc * math.sin(a_)]), fx, fy, rf, hgt, base)[0])
            ob.location = (fx + dc * math.cos(a_), fy + dc * math.sin(a_), gz_ + 0.5 * L_ * math.sin(tl) - 0.15 * cmu)
        else:
            ob.rotation_euler = (rr.uniform(-0.35, 0.35), rr.uniform(-0.2, 0.2), rr.uniform(0, 2 * math.pi))
        placed += 1
    print("FMB hero chips", placed)


def _log_frame(parts, pts, fx, fy, zmin, hgt, rf, LK):
    """Wood species hero: where the log lies. Its surface meets the stem foot square to the stem's own direction there
    (the stem grows out of the bark), the foot sunk a little into it. Returns centre c, axis a (horizontal, pointing
    away from the camera), outward normal n at the foot, radius Rl, foot point f [p]."""
    sv = np.array([tuple(parts["stem"].matrix_world @ v.co) for v in parts["stem"].data.vertices]) if "stem" in parts else pts
    z0, z1 = sv[:, 2].min(), sv[:, 2].max()
    band = sv[(sv[:, 2] > z0 + 0.18 * (z1 - z0)) & (sv[:, 2] < z0 + 0.35 * (z1 - z0))]
    f = np.array([fx, fy, zmin])
    ax = band.mean(0) - f
    ax /= max(np.linalg.norm(ax), 1e-9)
    if LK.get("_main_verts"):   # cluster: stems lean every way, so the log top faces straight up under the foot [p]
        ax = np.array([0.0, 0.0, 1.0])
    nh = np.array([ax[0], ax[1], 0.0])
    nh = nh / np.linalg.norm(nh) if np.linalg.norm(nh) > 1e-3 else np.array([1.0, 0.0, 0.0])
    if LK.get("_main_verts"):
        nh = np.array([0.0, 1.0, 0.0])   # log axis along x, as with the old shared base pad [p]
    a = np.array([-nh[1], nh[0], 0.0])
    if a[1] < 0:
        a = -a
    n = ax - ax.dot(a) * a
    n /= np.linalg.norm(n)
    Rl = LK.get("hero_log_r", 1.6) * hgt
    sink = LK.get("hero_log_bury", 0.06) * hgt + 0.5 * rf
    c = f - n * (Rl - sink)
    print("FMB hero log: radius %.4f units, centre %s, axis %s, foot normal %s" % (
        Rl, np.round(c, 3).tolist(), np.round(a, 3).tolist(), np.round(n, 3).tolist()))
    return {"c": c, "a": a, "n": n, "Rl": Rl, "f": f}


def _wood_props(sc, parts, rr, W, hgt, cmu, LK, plan):
    """Wood species hero (oyster mushroom: S4 "growing from the sides of logs or trees"; R1-R4 on bark): a bark-covered
    log lying on the litter, the fruit body growing out of its flank, moss on its upper side, bark from the profile's own
    photo (texture.hero_bark: the photo shows bark, so its colour is kept), and hero_cluster smaller copies out of the
    same log (R1/R2/R4 overlapping groups). Sizes, counts and colours are drawing choices [p]."""
    from mathutils import Matrix
    c, a, n, Rl, f = W["c"], W["a"], W["n"], W["Rl"], W["f"]
    e2 = np.cross(a, [0.0, 0.0, 1.0])
    e2 /= np.linalg.norm(e2)
    e3 = np.cross(e2, a)
    t0 = c.dot(a) - f.dot(a)                                     # foot's place along the axis = 0
    na, nl = (288 if LK.get("hero_foot_seat") else 144), 200   # finer round the log when feet are seated in it [p]
    tt = np.linspace(-LK.get("hero_log_front", 7.0) * hgt, LK.get("hero_log_back", 14.0) * hgt, nl)
    # angle 0 points straight down, so the bark texture's wrap seam sits under the log, out of view (oyster round 1:
    # with the fruit body on the log's flank the seam showed as a hard line across the bark) [p]
    ang = np.linspace(0, 2 * np.pi, na, endpoint=False) - np.pi / 2
    T, Aa = np.meshgrid(tt, ang, indexing="ij")
    Pn = np.stack([T / (0.9 * hgt), np.cos(Aa) * Rl / (0.25 * hgt), np.sin(Aa) * Rl / (0.25 * hgt)], -1).reshape(-1, 3)
    Pr = np.stack([T / (2.5 * hgt), np.cos(Aa) * 3 * Rl / (0.25 * hgt), np.sin(Aa) * 3 * Rl / (0.25 * hgt)], -1).reshape(-1, 3)
    rk = (1 + 0.035 * (fc.vnoise3(Pn, 1.0, 81, octaves=3) - 0.5) * 2               # lumpy, not a lathe tube
          + 0.018 * (fc.vnoise3(Pr, 1.0, 82, octaves=2) - 0.5) * 2                  # long bark ridges along the log
          + 0.04 * np.sin(T.ravel() / (6 * hgt) + 1.3))                             # slow swell along its length
    R_ = (Rl * rk).reshape(T.shape)
    O = c[None, None, :] + (T + t0 * 0)[..., None] * a[None, None, :]
    V = O + R_[..., None] * (np.cos(Aa)[..., None] * e2[None, None, :] + np.sin(Aa)[..., None] * e3[None, None, :])
    V = V.reshape(-1, 3)
    faces = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j)
             for i in range(nl - 1) for j in range(na)]
    m = bpy.data.materials.new("bark")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.9
    bs.inputs["Specular IOR Level"].default_value = 0.2
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "uv"
    hb = ((plan or {}).get("texture") or {}).get("hero_bark") or {}
    md = hb.get("maps_dir")
    tile = hb.get("patch_cm", 9.0) * cmu
    col_out, h_out = None, None
    if md and os.path.isdir(md):
        def tex(suffix, noncolor, scale, rot, off):
            fpath = next((os.path.join(md, x) for x in sorted(os.listdir(md)) if x.endswith(suffix)), None)
            if not fpath:
                return None
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (scale, scale, scale)
            mp.inputs["Rotation"].default_value = (0, 0, rot)
            mp.inputs["Location"].default_value = (off, 0.37 * off, 0)
            nt.links.new(uvn.outputs["UV"], mp.inputs["Vector"])
            im = nt.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(fpath, check_existing=True)
            if noncolor:
                im.image.colorspace_settings.name = "Non-Color"
            im.interpolation = "Cubic"
            nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
            return im
        mixn = nt.nodes.new("ShaderNodeTexNoise")              # two tilings blended by noise: no visible repeat
        mixn.inputs["Scale"].default_value = 1.2 / tile
        mixn.inputs["Detail"].default_value = 3.0
        nt.links.new(uvn.outputs["UV"], mixn.inputs["Vector"])
        ms_ = nt.nodes.new("ShaderNodeMapRange")
        ms_.inputs["From Min"].default_value, ms_.inputs["From Max"].default_value = 0.42, 0.58
        nt.links.new(mixn.outputs["Fac"], ms_.inputs["Value"])
        cs, hs = [], []
        for sc_, rot, off in ((1 / tile, 0.0, 0.0), (0.83 / tile, 1.5708, 0.43)):
            cs.append(tex("_base_color.png", False, sc_, rot, off))
            hs.append(tex("_height.png", True, sc_, rot, off))
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        nt.links.new(ms_.outputs["Result"], mc.inputs["Factor"])
        nt.links.new(cs[0].outputs["Color"], mc.inputs[6])
        nt.links.new(cs[1].outputs["Color"], mc.inputs[7])
        col_out = mc.outputs[2]
        bt_ = LK.get("hero_bark_tint")
        if bt_:   # [hex, k]: multiply the bark photo toward a darker wet-wood tone (shiitake 30 Oct: R1's wet glints
            # baked into the photo colour read as pale granite); off by default [p]
            tb_ = nt.nodes.new("ShaderNodeMix")
            tb_.data_type = "RGBA"
            tb_.blend_type = "MULTIPLY"
            tb_.inputs["Factor"].default_value = bt_[1]
            nt.links.new(col_out, tb_.inputs[6])
            tb_.inputs[7].default_value = tuple(fc.hexc(bt_[0])) + (1,)
            col_out = tb_.outputs[2]
        mh = nt.nodes.new("ShaderNodeMix")
        nt.links.new(ms_.outputs["Result"], mh.inputs["Factor"])
        nt.links.new(hs[0].outputs["Color"], mh.inputs[2])
        nt.links.new(hs[1].outputs["Color"], mh.inputs[3])
        h_out = mh.outputs[0]
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0 / tile
        nz.inputs["Detail"].default_value = 8.0
        nt.links.new(uvn.outputs["UV"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = tuple(fc.hexc("#2E261E")) + (1,)
        cr.color_ramp.elements[1].color = tuple(fc.hexc("#8A8070")) + (1,)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        col_out, h_out = cr.outputs["Color"], nz.outputs["Fac"]
    # moss on the upper side of the log (R3/R4 logs carry moss), patchy [p]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sz_ = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sz_.inputs[0])
    up = nt.nodes.new("ShaderNodeMapRange")
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = 0.25, 0.85
    nt.links.new(sz_.outputs["Z"], up.inputs["Value"])
    mn = nt.nodes.new("ShaderNodeTexNoise")
    mn.inputs["Scale"].default_value = 0.6 / tile
    mn.inputs["Detail"].default_value = 6.0
    nt.links.new(uvn.outputs["UV"], mn.inputs["Vector"])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    nt.links.new(up.outputs["Result"], mm.inputs[0])
    nt.links.new(mn.outputs["Fac"], mm.inputs[1])
    mt = nt.nodes.new("ShaderNodeMapRange")
    mk = LK.get("hero_moss", 0.5)
    mt.inputs["From Min"].default_value, mt.inputs["From Max"].default_value = 0.5 - 0.25 * mk, 0.56 - 0.25 * mk
    nt.links.new(mm.outputs[0], mt.inputs["Value"])
    mfine = nt.nodes.new("ShaderNodeTexNoise")
    mfine.inputs["Scale"].default_value = 1.0 / (0.25 * cmu)
    mfine.inputs["Detail"].default_value = 8.0
    nt.links.new(uvn.outputs["UV"], mfine.inputs["Vector"])
    mcol = nt.nodes.new("ShaderNodeValToRGB")
    mcol.color_ramp.elements[0].color = tuple(fc.hexc("#26310F")) + (1,)
    mcol.color_ramp.elements[1].color = tuple(fc.hexc("#6E7E2C")) + (1,)
    nt.links.new(mfine.outputs["Fac"], mcol.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mt.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(col_out, mix.inputs[6])
    nt.links.new(mcol.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    hm = nt.nodes.new("ShaderNodeMix")                           # moss: fine fuzzy relief instead of bark cracks
    nt.links.new(mt.outputs["Result"], hm.inputs["Factor"])
    nt.links.new(h_out, hm.inputs[2])
    nt.links.new(mfine.outputs["Fac"], hm.inputs[3])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.35 * cmu
    nt.links.new(hm.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ob = _mesh_obj("log", V, faces, m)
    log_ob = ob
    me = ob.data
    uv = me.uv_layers.new(name="uv")
    arc = (Aa * Rl).ravel()
    uvs = []
    for (i0, i1, i2, i3) in faces:
        for vi in (i0, i1, i2, i3):
            uvs.append((arc[vi], T.ravel()[vi]))
    # the wrap column: faces whose corner j+1 wrapped to 0 take u = full circumference there
    k = 0
    for (i0, i1, i2, i3) in faces:
        if i0 % na == na - 1:
            uvs[k + 1] = (2 * np.pi * Rl, uvs[k + 1][1])
            uvs[k + 2] = (2 * np.pi * Rl, uvs[k + 2][1])
        k += 4
    uv.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    # hero_trunks: blurred standing trunks far behind (R1/R2/R4 photos are taken in woodland), so the top of the frame
    # is not a flat studio backdrop; same bark material, slight taper, from the litter floor up out of frame [p]
    for k in range(int(LK.get("hero_trunks", 0))):
        tx = f[0] + rr.uniform(-26, 26) * hgt
        ty = f[1] + rr.uniform(16, 40) * hgt
        rt = rr.uniform(1.5, 4.0) * hgt
        nh, nr = 12, 40
        zs = np.linspace(W.get("base", c[2] - Rl) - hgt, W.get("base", c[2] - Rl) + 45 * hgt, nh)
        ar = np.linspace(0, 2 * np.pi, nr, endpoint=False)
        vs = [(tx + rt * (1 - 0.004 * (z_ - zs[0]) / hgt) * math.cos(q_), ty + rt * (1 - 0.004 * (z_ - zs[0]) / hgt) * math.sin(q_), z_)
              for z_ in zs for q_ in ar]
        fs = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j) for i in range(nh - 1) for j in range(nr)]
        tob = _mesh_obj(f"trunk{k}", vs, fs, m)
        tuv = tob.data.uv_layers.new(name="uv")
        lu = []
        for fc_ in fs:
            for vi in fc_:
                lu.append(((vi % nr) / nr * 2 * np.pi * rt, zs[vi // nr]))
        for q in range(len(fs)):
            if fs[q][0] % nr == nr - 1:
                lu[4 * q + 1] = (2 * np.pi * rt, lu[4 * q + 1][1])
                lu[4 * q + 2] = (2 * np.pi * rt, lu[4 * q + 2][1])
        tuv.data.foreach_set("uv", np.array(lu, np.float32).ravel())
    # hero_cluster: smaller copies out of the same log, round its flank and along it (overlapping group) [p]
    slots = LK.get("hero_cluster_slots", [[-0.42, 0.9, 0.72], [0.3, 1.7, 0.62], [-0.15, -1.3, 0.55], [0.5, 2.6, 0.5]])
    feet = [np.array(f, float)]
    age = LK.get("hero_cluster_age")   # [[copy indices], hex, k]: older, paler copies with faint cracks [p]
    for k in range(int(LK.get("hero_cluster", 0))):
        d_, s_along, s_ = slots[k % len(slots)][:3]
        d_ += rr.uniform(-0.06, 0.06)
        s_ *= rr.uniform(0.92, 1.08)
        spin = rr.uniform(-0.35, 0.35)
        # optional 4th / 5th slot values [lean rad, lean direction rad] (beech mushroom round 1, both critics: a tight
        # cluster from one base, R1/R2): the copy tilts about its own foot, so feet stay together and caps splay out;
        # direction 0 = along the log axis; 3-value slots rebuild unchanged [p]
        Ml = Matrix.Identity(4)
        if len(slots[k % len(slots)]) >= 5:
            ln_, ld_ = slots[k % len(slots)][3:5]
            v_ = math.cos(ld_) * a + math.sin(ld_) * np.cross(n, a)
            ax_ = np.cross(n, v_)
            Ml = Matrix.Rotation(ln_, 4, tuple(ax_ / max(np.linalg.norm(ax_), 1e-9)))
        Mx = (Matrix.Translation(tuple(c)) @ Matrix.Rotation(d_, 4, tuple(a)) @ Matrix.Translation(tuple(-c))
              @ Matrix.Translation(tuple(a * s_along * hgt)) @ Matrix.Translation(tuple(f)) @ Ml
              @ Matrix.Rotation(spin, 4, tuple(n)) @ Matrix.Scale(s_, 4) @ Matrix.Translation(tuple(-f)))
        feet.append(np.array(Mx @ Vector(tuple(f))))
        for pn_, o in parts.items():
            cp = o.copy()
            sc.collection.objects.link(cp)
            cp.matrix_world = Mx @ o.matrix_world
            if age and k in age[0] and pn_ == "top" and cp.data.materials:
                # bitter oyster round 1 myco (S1 "wrinkled and somewhat cracked-scaly in age", S5 "turn paler as they
                # age"): this copy's cap top mixed toward the profile's pale hex, with faint darker crack lines from a
                # Voronoi edge pattern (~1.5 mm cells) [p]; off by default
                cp.data = o.data.copy()
                ma_ = cp.data.materials[0].copy()
                cp.data.materials[0] = ma_
                nt_ = ma_.node_tree
                bs_ = next(nd for nd in nt_.nodes if nd.type == "BSDF_PRINCIPLED")
                if bs_.inputs["Base Color"].links:
                    src = bs_.inputs["Base Color"].links[0].from_socket
                    mp_ = nt_.nodes.new("ShaderNodeMix")
                    mp_.data_type = "RGBA"
                    mp_.inputs[0].default_value = age[2]
                    mp_.inputs[7].default_value = tuple(fc.hexc(age[1])) + (1,)
                    nt_.links.new(src, mp_.inputs[6])
                    tc_ = nt_.nodes.new("ShaderNodeTexCoord")
                    vo_ = nt_.nodes.new("ShaderNodeTexVoronoi")
                    vo_.feature = "DISTANCE_TO_EDGE"
                    vo_.inputs["Scale"].default_value = 1.0 / (0.15 * cmu)
                    nt_.links.new(tc_.outputs["Object"], vo_.inputs["Vector"])
                    mr_ = nt_.nodes.new("ShaderNodeMapRange")   # 1 on a crack line, 0 off it
                    mr_.inputs["From Min"].default_value, mr_.inputs["From Max"].default_value = 0.0, 0.03
                    mr_.inputs["To Min"].default_value, mr_.inputs["To Max"].default_value = 1.0, 0.0
                    nt_.links.new(vo_.outputs["Distance"], mr_.inputs["Value"])
                    pn_ = nt_.nodes.new("ShaderNodeTexNoise")   # cracks only in patches, not a net over the cap
                    pn_.inputs["Scale"].default_value = 1.0 / (0.5 * cmu)
                    nt_.links.new(tc_.outputs["Object"], pn_.inputs["Vector"])
                    pr_ = nt_.nodes.new("ShaderNodeMapRange")
                    pr_.inputs["From Min"].default_value, pr_.inputs["From Max"].default_value = 0.5, 0.62
                    nt_.links.new(pn_.outputs["Fac"], pr_.inputs["Value"])
                    m1_ = nt_.nodes.new("ShaderNodeMath")
                    m1_.operation = "MULTIPLY"
                    nt_.links.new(mr_.outputs["Result"], m1_.inputs[0])
                    nt_.links.new(pr_.outputs["Result"], m1_.inputs[1])
                    m2_ = nt_.nodes.new("ShaderNodeMath")
                    m2_.operation = "MULTIPLY"
                    nt_.links.new(m1_.outputs[0], m2_.inputs[0])
                    m2_.inputs[1].default_value = age[3] if len(age) > 3 else 0.35   # crack strength [p]
                    mu_ = nt_.nodes.new("ShaderNodeMix")      # crack lines toward the profile's dark cap hex
                    mu_.data_type = "RGBA"
                    nt_.links.new(m2_.outputs[0], mu_.inputs[0])
                    nt_.links.new(mp_.outputs[2], mu_.inputs[6])
                    mu_.inputs[7].default_value = tuple(fc.hexc(age[4] if len(age) > 4 else "#A5897B")) + (1,)
                    nt_.links.new(mu_.outputs[2], bs_.inputs["Base Color"])
    seat = LK.get("hero_foot_seat")
    if seat:
        # [sink x hgt, radius x hgt] (bitter oyster round 1, both critics: stem tips hung in the air above the lumpy
        # log; S7 "tapering towards the substrate"): the bark rises round every foot (main fruit body and copies) so each
        # foot ends sink deep in the wood, the rise fading out over radius: the stub flares into the wood [p]
        sk_, rd_ = seat[0] * hgt, seat[1] * hgt
        co = np.array([tuple(v.co) for v in log_ob.data.vertices])
        rel = co - c
        al_ = rel @ a
        radv = rel - al_[:, None] * a[None, :]
        rv = np.linalg.norm(radv, axis=1)
        un_ = radv / np.maximum(rv, 1e-9)[:, None]
        for p_ in feet:
            rp_ = (p_ - c) - ((p_ - c) @ a) * a
            dp_ = np.linalg.norm(rp_)
            w_ = np.clip(1 - np.linalg.norm(co - p_, axis=1) / rd_, 0, 1)
            w_ = w_ * w_ * (3 - 2 * w_) * (un_ @ (rp_ / max(dp_, 1e-9)) > 0.5)
            rv = np.maximum(rv, rv + w_ * (dp_ + sk_ - rv))
        co = c + al_[:, None] * a[None, :] + un_ * rv[:, None]
        log_ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
        log_ob.data.update()
        print("FMB hero foot seat: %d feet seated, sink %.4f, radius %.4f units" % (len(feet), sk_, rd_))
    if LK.get("hero_log_cover"):
        _log_cover(rr, log_ob, feet, a, hgt, cmu, LK)


def _log_cover(rr, log_ob, feet, a, hgt, cmu, LK):
    """hero_log_cover [moss shoots, needles, reach x height, foot share] (snowbank fairy helmet, 31 Oct: R1's cluster
    rises from a moss-covered rotting conifer log; hero_moss_shoots / hero_needles lie on the litter floor under the
    log, so on a wood hero the feet stood on bare painted bark): feathery moss shoots and needles placed ON the log's
    own surface round the feet, each dropped onto the log mesh by a ray cast (follows the lumps and the foot seats),
    standing along the surface normal; `foot share` of the shoots packed within ~2 foot radii of a foot so the bases
    sit down in moss. Colours hero_turf_cols / hero_needle_cols. Off by default; counts and sizes are drawing choices [p]."""
    from mathutils import Vector
    n_moss, n_needle, reach, fshare = (list(LK["hero_log_cover"]) + [0.3])[:4]
    lmin, lmax = (LK.get("hero_moss_shoots") or [0, 0, 0.3, 1.2])[2:4]
    nmin, nmax, nw = (LK.get("hero_needles") or [0, 1.5, 3.0, 0.08])[1:4]
    mat = _random_mat("logmoss", LK.get("hero_turf_cols", ["#192705", "#3B4F14", "#678043"]), 0.7, bump=0.3)
    nm = _random_mat("logneedle", LK.get("hero_needle_cols", ["#5E4634", "#7A5C44", "#A18971"]), 0.7, bump=0.3)
    Mi = log_ob.matrix_world.inverted()
    ft = [np.array(p_, float) for p_ in feet]
    keep = 0.035 * hgt                        # no prop through a stem [p]
    side0 = np.cross(a, [0.0, 0.0, 1.0])
    side0 /= max(np.linalg.norm(side0), 1e-9)

    def drop(x, y):
        top = max(p_[2] for p_ in ft) + 3 * hgt
        ok, loc, nrm, _ = log_ob.ray_cast(Mi @ Vector((x, y, top)), Vector((0.0, 0.0, -1.0)))
        if not ok:
            return None, None
        p_ = np.array(log_ob.matrix_world @ loc)
        nv = np.array((log_ob.matrix_world.to_3x3() @ nrm).normalized())
        return p_, (nv if nv[2] >= 0 else -nv)   # the log's faces wind inward: face the normal outward (up) [p]

    def spot(foot_pack):
        f_ = ft[rr.randrange(len(ft))]
        if foot_pack:
            d_ = rr.uniform(0.03, 0.2) * hgt
            q_ = rr.uniform(0, 2 * math.pi)
            off = d_ * (math.cos(q_) * a + math.sin(q_) * side0)
        else:
            off = rr.gauss(0, reach * hgt) * a + rr.gauss(0, 0.45 * reach * hgt) * side0
        x, y = f_[0] + off[0], f_[1] + off[1]
        p_, nv = drop(x, y)
        if p_ is None or nv[2] < 0.25:          # only the log's upper side
            return None, None
        if min(np.hypot(p_[0] - q[0], p_[1] - q[1]) for q in ft) < keep:
            return None, None
        return p_, nv

    groups = 16
    G = [([], []) for _ in range(groups)]
    placed = 0
    for k in range(int(n_moss)):
        p0, nv = spot(rr.random() < fshare)
        if p0 is None:
            continue
        L = rr.uniform(lmin, lmax) * cmu
        t1 = np.cross(nv, [rr.uniform(-1, 1), rr.uniform(-1, 1), 0.0])
        t1 /= max(np.linalg.norm(t1), 1e-9)
        phi = rr.uniform(0.35, 1.1)
        fwd = math.cos(phi) * nv + math.sin(phi) * t1
        side = np.cross(nv, t1)
        droop = rr.uniform(0.1, 0.3)
        V, F = G[k % groups]
        o = len(V)
        pts = [p0 - 0.04 * cmu * nv + fwd * L * (i / 5) - nv * droop * L * (i / 5) ** 2 for i in range(6)]
        w = 0.018 * cmu
        for p_ in pts:
            V += [tuple(p_ - side * w), tuple(p_ + side * w)]
        for i in range(5):
            F.append((o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2))
        for i in range(1, 6):
            t = i / 5.5
            p_ = pts[0] + (pts[-1] - pts[0]) * t
            ll = L * 0.3 * (1 - 0.75 * t) * rr.uniform(0.8, 1.2)
            for sg in (-1, 1):
                q = len(V)
                tip = p_ + side * sg * ll * 0.85 + fwd * ll * 0.45 - nv * 0.1 * ll
                lw = 0.05 * cmu * (1 - 0.5 * t)
                V += [tuple(p_ - fwd * lw), tuple(p_ + fwd * lw), tuple(tip)]
                F.append((q, q + 1, q + 2))
        placed += 1
    for g, (V, F) in enumerate(G):
        if V:
            _mesh_obj(f"logmoss{g}", V, F, mat)
    GN = [([], []) for _ in range(8)]
    nn = 0
    for k in range(int(n_needle)):
        p0, nv = spot(False)
        if p0 is None:
            continue
        L_ = rr.uniform(nmin, nmax) * cmu
        W_ = nw * cmu * rr.uniform(0.8, 1.2)
        u = np.cross(nv, [math.cos(k * 2.399), math.sin(k * 2.399), 0.0])
        u /= max(np.linalg.norm(u), 1e-9)
        v = np.cross(nv, u)
        e_ = [p0 + nv * 0.01 * cmu + s1 * u * L_ / 2 + s2 * v * W_ / 2 * (0.3 if abs(s1) > 0 else 1)
              for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        VN, FN = GN[k % 8]
        o = len(VN)
        VN += [tuple(x_) for x_ in e_] + [tuple(x_ + nv * 0.4 * W_) for x_ in e_]
        FN += [(o, o + 1, o + 2, o + 3), (o + 7, o + 6, o + 5, o + 4), (o, o + 4, o + 5, o + 1), (o + 1, o + 5, o + 6, o + 2),
               (o + 2, o + 6, o + 7, o + 3), (o + 3, o + 7, o + 4, o)]
        nn += 1
    for g, (VN, FN) in enumerate(GN):
        if VN:
            _mesh_obj(f"logneedles{g}", VN, FN, nm)
    print("FMB hero log cover: %d moss shoots, %d needles on the log" % (placed, nn))


def _cone_r(t, Rc):
    """Cone outline along its axis (t 0 = stalk end, 1 = tip): ovoid, blunt base, narrower tip [p]."""
    t = np.clip(t, 0.0, 1.0)
    return Rc * np.sin(np.pi * (0.03 + 0.94 * t)) ** 0.55 * (1 - 0.18 * t)


def _cone_frame(fx, fy, zmin, cmu, LK):
    """Cone species hero (fir-cone mushroom, 30 Oct: R1 / R3 fruit bodies rise from a Douglas-fir cone lying in moss and
    needle litter; Luke's hero rule: the right substrate, base sunk in it): where the cone lies. The main foot sits
    between the scales on the cone's upper flank (hero_cone_seat [place along the axis 0..1, angle from straight up
    toward the camera, deg]), hero_cone_foot_cm deep inside the scale shell; the cone lies hero_cone_sink of its
    diameter below the litter line. Cone size hero_cone_cm [length, width] is a drawing choice by eye from R3 (cone
    beside fingers), not a fungus fact [p]."""
    Lc, Wc = [v * cmu for v in LK.get("hero_cone_cm", [5.5, 2.8])]
    Rc = Wc / 2
    yaw = math.radians(LK.get("hero_cone_yaw", 20.0))
    a = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    side = np.cross(up, a)
    if side[1] > 0:                      # side points toward the camera (-y)
        side = -side
    s0, phi0 = LK.get("hero_cone_seat", [0.55, 30.0])
    ph = math.radians(phi0)
    nrm = math.cos(ph) * up + math.sin(ph) * side
    rs = float(_cone_r(s0, Rc))
    f = np.array([fx, fy, zmin])
    c = f - nrm * (rs - LK.get("hero_cone_foot_cm", 0.25) * cmu) - a * ((s0 - 0.5) * Lc)
    base = c[2] - Rc + 2 * Rc * LK.get("hero_cone_sink", 0.35)
    print("FMB hero cone: %.2f x %.2f units, centre %s, axis %s, litter line %.4f" % (
        Lc, Wc, np.round(c, 3).tolist(), np.round(a, 3).tolist(), base))
    return {"c": c, "a": a, "up": up, "side": side, "Lc": Lc, "Rc": Rc, "f": f, "base": base}


def _cone_props(sc, parts, rr, C, hgt, cmu, LK, plan):
    """The cone itself and hero_cluster smaller copies rising from it (R1: four fruit bodies from one cone; R3: several
    on one cone). Scales on a golden-angle spiral, open and weathered (R1 / R3 cones lie open), each a cupped woody plate
    with a rounded end; Douglas-fir three-pointed bracts between them (hero_cone_bracts share; R1 cone at left shows
    them); a dark core inside. Scale colours hero_cone_cols, sampled from the profile's own R1 / R3 cones; the R1 cone
    photo patch (texture.hero_cone) adds light / dark mottling and relief. Copies: hero_cluster_slots
    [[place along the axis 0..1, angle round the axis from straight up toward the camera (deg), scale, lean rad,
    lean direction rad], ...]; stems grow upward, so a copy only leans. Counts, sizes and angles are drawing choices [p]."""
    from mathutils import Matrix
    c, a, up, side, Lc, Rc = C["c"], C["a"], C["up"], C["side"], C["Lc"], C["Rc"]
    f = np.array(C["f"], float)
    dip = LK.get("hero_cone_foot_cm", 0.25) * cmu

    def surf(t, phi_deg, inset):
        ph = math.radians(phi_deg)
        ur = math.cos(ph) * up + math.sin(ph) * side
        return c + a * ((t - 0.5) * Lc) + ur * (float(_cone_r(t, Rc)) - inset)
    # ---- copies first, so no scale is drawn through a stem
    feet = [f]
    for k, sl in enumerate(LK.get("hero_cluster_slots", [])[:int(LK.get("hero_cluster", 0))]):
        t_, phd_, s_ = sl[:3]
        ln_, ld_ = (sl[3], sl[4]) if len(sl) >= 5 else (0.0, 0.0)
        p_ = surf(t_, phd_, dip * s_)
        lv = np.array([math.cos(ld_), math.sin(ld_), 0.0])
        ax_ = np.cross([0.0, 0.0, 1.0], lv)
        Ml = Matrix.Rotation(ln_, 4, tuple(ax_ / max(np.linalg.norm(ax_), 1e-9))) if ln_ else Matrix.Identity(4)
        Mx = (Matrix.Translation(tuple(p_)) @ Ml @ Matrix.Rotation(rr.uniform(0, 2 * math.pi), 4, "Z")
              @ Matrix.Scale(s_, 4) @ Matrix.Translation(tuple(-f)))
        for o in parts.values():
            cp = o.copy()
            sc.collection.objects.link(cp)
            cp.matrix_world = Mx @ o.matrix_world
        feet.append(p_)
    # ---- scales
    pal = [np.array(fc.hexc(h)) for h in LK.get("hero_cone_cols", ["#2E272E", "#3D3439", "#4B2724", "#6C383B", "#724945"])]
    N = int(LK.get("hero_cone_scales", 120))
    bshare = LK.get("hero_cone_bracts", 0.5)
    bhex = np.array(fc.hexc(LK.get("hero_cone_bract_hex", "#6D5847")))
    nu, nv = 7, 5
    V, F, CL, BV, BF, BC = [], [], [], [], [], []
    clear_r = LK.get("hero_cone_clear_cm", 0.12) * cmu
    skipped = 0
    for i in range(N):
        t = 0.02 + 0.96 * (i + 0.5) / N
        phi = i * 2.399963 + rr.uniform(-0.1, 0.1)
        r = float(_cone_r(t, Rc))
        rc = LK.get("hero_cone_inner", 0.62) * r      # scale base: shingles lying on the cone surface, tips toward
        ur = math.cos(phi) * up + math.sin(phi) * side   # the cone's tip, so its rounded ends show from the side [p]
        op = math.radians(LK.get("hero_cone_open", 25.0) + rr.uniform(-6, 6))
        d = math.cos(op) * a + math.sin(op) * ur
        w = np.cross(ur, a)
        w /= np.linalg.norm(w)
        nn = np.cross(d, w)
        nn /= np.linalg.norm(nn)
        if nn.dot(ur) < 0:
            nn = -nn
        Ls = LK.get("hero_cone_scale_cm", 1.0) * cmu * (0.55 + 0.45 * r / Rc) * rr.uniform(0.9, 1.08)
        Ws = min(2 * math.pi * r / LK.get("hero_cone_round", 8.0), 1.2 * Ls) * rr.uniform(0.95, 1.15)   # scales round [p]
        p0 = c + a * ((t - 0.5) * Lc) + ur * rc
        pc = p0 + d * 0.75 * Ls
        if min(np.linalg.norm(pc - q) for q in feet) < clear_r + 0.15 * Ws:
            skipped += 1                             # a gap in the scales where a stem comes out
            continue
        cup, bow = rr.uniform(0.06, 0.14), rr.uniform(0.04, 0.12)
        col = pal[rr.randrange(len(pal))] * rr.uniform(0.85, 1.12)
        o = len(V)
        for iu in range(nu):
            u = iu / (nu - 1)
            hw = 0.5 * Ws * (0.4 + 0.6 * math.sin(0.5 * math.pi * min(u / 0.6, 1.0)))
            if u > 0.6:
                hw *= max(math.sqrt(max(1 - ((u - 0.6) / 0.42) ** 2, 0.0)), 0.25)
            for iv in range(nv):
                v = iv / (nv - 1) * 2 - 1
                p = p0 + d * u * Ls + w * v * hw + nn * (cup * Ws * v * v - bow * Ls * u * u)
                V.append(tuple(p))
                CL.append(tuple(np.clip(col * (0.45 + 0.55 * u ** 1.5), 0, 1)))   # darker deep in the cone [p]
        F += [(o + iu * nv + iv, o + iu * nv + iv + 1, o + (iu + 1) * nv + iv + 1, o + (iu + 1) * nv + iv)
              for iu in range(nu - 1) for iv in range(nv - 1)]
        if rr.random() < bshare:   # three-pointed bract from under the scale, a little longer and narrower [p]
            ob_ = math.radians(4)
            d2 = math.cos(op - ob_) * a + math.sin(op - ob_) * ur
            q0 = p0 - nn * 0.04 * Ls
            Lb, Wb = LK.get("hero_cone_bract_len", 1.12) * Ls, 0.22 * Ws
            o2 = len(BV)
            rows = [(0.0, 0.5), (0.45, 0.5), (0.8, 0.55)]
            for ub, hwk in rows:
                for vb in (-1, 0, 1):
                    BV.append(tuple(q0 + d2 * ub * Lb + w * vb * hwk * Wb))
            BV += [tuple(q0 + d2 * 1.0 * Lb + w * (-0.95) * Wb), tuple(q0 + d2 * 1.12 * Lb), tuple(q0 + d2 * 1.0 * Lb + w * 0.95 * Wb)]
            for rb in range(3):
                BF += [(o2 + rb * 3, o2 + rb * 3 + 1, o2 + rb * 3 + 4, o2 + rb * 3 + 3),
                       (o2 + rb * 3 + 1, o2 + rb * 3 + 2, o2 + rb * 3 + 5, o2 + rb * 3 + 4)]
            BC += [tuple(np.clip(bhex * rr.uniform(0.8, 1.15), 0, 1))] * 12
    mat = _attr_mat("cone_scale", 0.85, spec=0.25)
    hc = ((plan or {}).get("texture") or {}).get("hero_cone") or {}
    md = hc.get("maps_dir")
    if md and os.path.isdir(md):   # photo light / dark and relief over the per-scale colours (object space) [p]
        nt = mat.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        sc_ = 1.0 / (hc.get("patch_cm", 1.5) * cmu)
        mp.inputs["Scale"].default_value = (sc_, sc_, sc_)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        def img(suffix):
            fp = next((os.path.join(md, x) for x in sorted(os.listdir(md)) if x.endswith(suffix)), None)
            if not fp:
                return None
            im = nt.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(fp, check_existing=True)
            im.image.colorspace_settings.name = "Non-Color"
            im.projection = "BOX"
            im.projection_blend = 0.3
            nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
            return im
        hi_, ci_ = img("_height.png"), img("_base_color.png")
        at = next(n for n in nt.nodes if n.type == "ATTRIBUTE")
        if ci_:
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(ci_.outputs["Color"], bw.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.7
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.6, 1.3
            nt.links.new(bw.outputs[0], mr.inputs["Value"])
            mu = nt.nodes.new("ShaderNodeVectorMath")
            mu.operation = "MULTIPLY"
            nt.links.new(at.outputs["Color"], mu.inputs[0])
            nt.links.new(mr.outputs["Result"], mu.inputs[1])
            nt.links.new(mu.outputs[0], bs.inputs["Base Color"])
        if hi_:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 0.8
            bp.inputs["Distance"].default_value = 0.05 * cmu
            nt.links.new(hi_.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    sob = _put_mesh("cone_scales", V, F, CL, None, mat)
    so = sob.modifiers.new("thick", "SOLIDIFY")
    so.thickness = LK.get("hero_cone_scale_t_cm", 0.07) * cmu
    so.offset = -1.0
    if BV:
        bob = _put_mesh("cone_bracts", BV, BF, BC, None, _attr_mat("cone_bract", 0.8, spec=0.2))
        sb = bob.modifiers.new("thick", "SOLIDIFY")
        sb.thickness = 0.025 * cmu
    # dark core between the scales
    nt_, na_ = 24, 20
    cv, cf, cc = [], [], []
    for it in range(nt_):
        t = it / (nt_ - 1)
        rr_ = 0.36 * float(_cone_r(t, Rc)) + 0.02 * cmu
        for ia in range(na_):
            q = 2 * math.pi * ia / na_
            cv.append(tuple(c + a * ((t - 0.5) * Lc * 1.02) + rr_ * (math.cos(q) * up + math.sin(q) * side)))
            cc.append(tuple(fc.hexc("#21150F")))
    cf = [(it * na_ + ia, it * na_ + (ia + 1) % na_, (it + 1) * na_ + (ia + 1) % na_, (it + 1) * na_ + ia)
          for it in range(nt_ - 1) for ia in range(na_)]
    _put_mesh("cone_core", cv, cf, cc, None, _attr_mat("cone_core", 0.9, spec=0.2))
    print("FMB hero cone: %d scales (%d left open for stems), %d bracts, %d copies" % (
        N - skipped, skipped, len(BV) // 12, len(feet) - 1))


def _trunk_frame(parts, zmin, cmu, LK):
    """Shelf hero: where the standing trunk is. The bracket's back (the plane through its local origin, square to its
    local +x, turned by hero_yaw) sits hero_trunk_sink_cm deep in the bark of a vertical trunk of radius hero_trunk_r_cm;
    the bracket is bent round the trunk's curve so its two side ends stay in the bark too (hero only: the game model was
    exported before). Ground hero_trunk_lift_cm below the bracket. Sizes [p] (R1/R5/R6: brackets on trunks, a stump and
    a log; no source gives the height on the trunk)."""
    yaw = math.radians(LK.get("hero_yaw", 0.0))
    n = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    tg = np.array([-n[1], n[0], 0.0])
    Rt = LK.get("hero_trunk_r_cm", 25.0) * cmu
    sink = LK.get("hero_trunk_sink_cm", 0.5) * cmu
    for o in parts.values():                     # bend round the trunk: x' = x - sag(y) (mesh data, hero only)
        M = np.array(o.matrix_world)
        Mi = np.linalg.inv(M)
        co = np.array([tuple(v.co) for v in o.data.vertices])
        w = co @ M[:3, :3].T + M[:3, 3]
        y_ = w @ tg
        sag = Rt - np.sqrt(np.maximum(Rt * Rt - y_ * y_, 0.0))
        w = w - sag[:, None] * n[None, :]
        o.data.vertices.foreach_set("co", ((w - M[:3, 3]) @ Mi[:3, :3].T).astype(np.float32).ravel())
        o.data.update()
    c = -n * (Rt - sink)
    base = zmin - LK.get("hero_trunk_lift_cm", 7.0) * cmu
    print("FMB hero trunk: radius %.4f units, centre %s, wall normal %s, ground %.4f" % (Rt, np.round(c, 3).tolist(),
                                                                                         np.round(n, 3).tolist(), base))
    return {"c": c, "n": n, "Rt": Rt, "base": base}


def _trunk_props(sc, parts, rr, T, hgt, cmu, LK, plan):
    """Shelf hero (northern red belt R1/R6: brackets on a standing trunk / stump, moss at its foot, litter round it):
    a lumpy vertical bark trunk from below the litter up out of frame, bark from the profile's own photo (texture
    .hero_bark: it shows bark, so its colour is kept), moss thick at the foot and in patches up the bark (R6), blurred
    standing trunks far behind (hero_trunks), and hero_cluster smaller copies round the same trunk (S6 "growing alone or
    gregariously") at hero_cluster_slots [[turn round the trunk rad, height cm, scale], ...]. Counts and sizes [p]."""
    from mathutils import Matrix
    c, Rt, base = T["c"], T["Rt"], T["base"]
    na, nz = 160, 120
    zs = np.linspace(base - 0.3 * Rt, base + LK.get("hero_trunk_h_cm", 90.0) * cmu, nz)
    ang = np.linspace(0, 2 * np.pi, na, endpoint=False) + math.atan2(T["n"][1], T["n"][0]) + np.pi   # seam at the back
    Z, Aa = np.meshgrid(zs, ang, indexing="ij")
    Pn = np.stack([np.cos(Aa) * 2.0, np.sin(Aa) * 2.0, Z / (0.25 * Rt)], -1).reshape(-1, 3)
    Pr = np.stack([np.cos(Aa) * 9.0, np.sin(Aa) * 9.0, Z / (1.5 * Rt)], -1).reshape(-1, 3)
    foot = np.clip(1 - (Z.ravel() - base) / (0.5 * Rt), 0, 1) ** 2               # root flare at the foot
    rk = (1 + 0.05 * (fc.vnoise3(Pn, 1.0, 91, octaves=3) - 0.5) * 2 + 0.025 * (fc.vnoise3(Pr, 1.0, 92, octaves=2) - 0.5) * 2
          + 0.1 * foot * (0.6 + 0.8 * fc.vnoise3(Pn * 0.5, 1.0, 93)))
    R_ = (Rt * rk).reshape(Z.shape)
    V = np.stack([c[0] + R_ * np.cos(Aa), c[1] + R_ * np.sin(Aa), Z], -1).reshape(-1, 3)
    faces = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j)
             for i in range(nz - 1) for j in range(na)]
    m = bpy.data.materials.new("bark")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.9
    bs.inputs["Specular IOR Level"].default_value = 0.2
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "uv"
    hb = ((plan or {}).get("texture") or {}).get("hero_bark") or {}
    md = hb.get("maps_dir")
    tile = hb.get("patch_cm", 9.0) * cmu

    def tex(suffix, noncolor, scale, rot, off):
        fpath = next((os.path.join(md, x) for x in sorted(os.listdir(md)) if x.endswith(suffix)), None)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        mp.inputs["Rotation"].default_value = (0, 0, rot)
        mp.inputs["Location"].default_value = (off, 0.37 * off, 0)
        nt.links.new(uvn.outputs["UV"], mp.inputs["Vector"])
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(fpath, check_existing=True)
        if noncolor:
            im.image.colorspace_settings.name = "Non-Color"
        im.interpolation = "Cubic"
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
        return im
    mixn = nt.nodes.new("ShaderNodeTexNoise")                  # two tilings blended by noise: no visible repeat
    mixn.inputs["Scale"].default_value = 1.2 / tile
    nt.links.new(uvn.outputs["UV"], mixn.inputs["Vector"])
    ms_ = nt.nodes.new("ShaderNodeMapRange")
    ms_.inputs["From Min"].default_value, ms_.inputs["From Max"].default_value = 0.42, 0.58
    nt.links.new(mixn.outputs["Fac"], ms_.inputs["Value"])
    if md and os.path.isdir(md):
        cs, hs = [], []
        for sc_, rot, off in ((1 / tile, 0.0, 0.0), (0.83 / tile, 1.5708, 0.43)):
            cs.append(tex("_base_color.png", False, sc_, rot, off))
            hs.append(tex("_height.png", True, sc_, rot, off))
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        nt.links.new(ms_.outputs["Result"], mc.inputs["Factor"])
        nt.links.new(cs[0].outputs["Color"], mc.inputs[6])
        nt.links.new(cs[1].outputs["Color"], mc.inputs[7])
        col_out = mc.outputs[2]
        bt_ = LK.get("hero_bark_tint")
        if bt_:   # [hex, k]: multiply the bark photo toward a darker wet-wood tone (shiitake 30 Oct: R1's wet glints
            # baked into the photo colour read as pale granite); off by default [p]
            tb_ = nt.nodes.new("ShaderNodeMix")
            tb_.data_type = "RGBA"
            tb_.blend_type = "MULTIPLY"
            tb_.inputs["Factor"].default_value = bt_[1]
            nt.links.new(col_out, tb_.inputs[6])
            tb_.inputs[7].default_value = tuple(fc.hexc(bt_[0])) + (1,)
            col_out = tb_.outputs[2]
        mh = nt.nodes.new("ShaderNodeMix")
        nt.links.new(ms_.outputs["Result"], mh.inputs["Factor"])
        nt.links.new(hs[0].outputs["Color"], mh.inputs[2])
        nt.links.new(hs[1].outputs["Color"], mh.inputs[3])
        h_out = mh.outputs[0]
    else:
        nzn = nt.nodes.new("ShaderNodeTexNoise")
        nzn.inputs["Scale"].default_value = 3.0 / tile
        nzn.inputs["Detail"].default_value = 8.0
        nt.links.new(uvn.outputs["UV"], nzn.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = tuple(fc.hexc("#2E261E")) + (1,)
        cr.color_ramp.elements[1].color = tuple(fc.hexc("#8A8070")) + (1,)
        nt.links.new(nzn.outputs["Fac"], cr.inputs["Fac"])
        col_out, h_out = cr.outputs["Color"], nzn.outputs["Fac"]
    # moss: thick over the trunk foot, thinning upward into patches (R6) [p]
    pos = nt.nodes.new("ShaderNodeNewGeometry")
    sz_ = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(pos.outputs["Position"], sz_.inputs[0])
    up = nt.nodes.new("ShaderNodeMapRange")
    mh_ = LK.get("hero_moss_h_cm", [1.0, 9.0])
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = base + mh_[0] * cmu, base + mh_[1] * cmu
    up.inputs["To Min"].default_value, up.inputs["To Max"].default_value = 1.0, 0.25
    nt.links.new(sz_.outputs["Z"], up.inputs["Value"])
    mn = nt.nodes.new("ShaderNodeTexNoise")          # cushions: fine, distorted noise, so the edge is ragged [p]
    mn.inputs["Scale"].default_value = 2.5 / tile
    mn.inputs["Detail"].default_value = 8.0
    mn.inputs["Distortion"].default_value = 0.6
    nt.links.new(uvn.outputs["UV"], mn.inputs["Vector"])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    nt.links.new(up.outputs["Result"], mm.inputs[0])
    nt.links.new(mn.outputs["Fac"], mm.inputs[1])
    mt = nt.nodes.new("ShaderNodeMapRange")
    mt.inputs["From Min"].default_value, mt.inputs["From Max"].default_value = 0.42, 0.5
    nt.links.new(mm.outputs[0], mt.inputs["Value"])
    mfine = nt.nodes.new("ShaderNodeTexNoise")
    mfine.inputs["Scale"].default_value = 1.0 / (0.2 * cmu)
    mfine.inputs["Detail"].default_value = 8.0
    nt.links.new(uvn.outputs["UV"], mfine.inputs["Vector"])
    mcol = nt.nodes.new("ShaderNodeValToRGB")
    mcol.color_ramp.elements[0].color = tuple(fc.hexc("#25330F")) + (1,)
    mcol.color_ramp.elements[1].color = tuple(fc.hexc("#7A8A2E")) + (1,)
    nt.links.new(mfine.outputs["Fac"], mcol.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mt.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(col_out, mix.inputs[6])
    nt.links.new(mcol.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    hm = nt.nodes.new("ShaderNodeMix")
    nt.links.new(mt.outputs["Result"], hm.inputs["Factor"])
    nt.links.new(h_out, hm.inputs[2])
    nt.links.new(mfine.outputs["Fac"], hm.inputs[3])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.4 * cmu
    nt.links.new(hm.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ob = _mesh_obj("trunk", V, faces, m)
    uv = ob.data.uv_layers.new(name="uv")
    arc = ((Aa - Aa[0, 0]) * Rt).ravel()
    zr = Z.ravel()
    uvs = []
    for (i0, i1, i2, i3) in faces:
        for vi in (i0, i1, i2, i3):
            uvs.append((arc[vi], zr[vi]))
    k = 0
    for (i0, i1, i2, i3) in faces:              # wrap column: u = full circumference
        if i0 % na == na - 1:
            uvs[k + 1] = (2 * np.pi * Rt, uvs[k + 1][1])
            uvs[k + 2] = (2 * np.pi * Rt, uvs[k + 2][1])
        k += 4
    uv.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    # blurred standing trunks far behind (woodland), same bark [p]
    for k in range(int(LK.get("hero_trunks", 0))):
        tx = c[0] + rr.uniform(-6, 6) * Rt
        ty = c[1] + rr.uniform(5, 11) * Rt
        rt = rr.uniform(0.5, 1.2) * Rt
        nh, nr = 10, 40
        zz_ = np.linspace(base - Rt, base + 400 * cmu, nh)
        ar = np.linspace(0, 2 * np.pi, nr, endpoint=False)
        vs = [(tx + rt * math.cos(q_), ty + rt * math.sin(q_), z_) for z_ in zz_ for q_ in ar]
        fs = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j) for i in range(nh - 1) for j in range(nr)]
        tob = _mesh_obj(f"trunk_far{k}", vs, fs, m)
        tuv = tob.data.uv_layers.new(name="uv")
        lu = []
        for q in range(len(fs)):
            for vi in fs[q]:
                lu.append(((vi % nr) / nr * 2 * np.pi * rt, zz_[vi // nr]))
            if fs[q][0] % nr == nr - 1:
                lu[4 * q + 1] = (2 * np.pi * rt, lu[4 * q + 1][1])
                lu[4 * q + 2] = (2 * np.pi * rt, lu[4 * q + 2][1])
        tuv.data.foreach_set("uv", np.array(lu, np.float32).ravel())
    # smaller brackets round the same trunk (turn round its axis, up/down, scaled at the bark) [p]
    ax = (0.0, 0.0, 1.0)
    for k, (turn, dz_cm, s_) in enumerate(LK.get("hero_cluster_slots", [])[:int(LK.get("hero_cluster", 0))]):
        b_ = c + T["n"] * Rt                                      # bark point behind the main bracket
        Mx = (Matrix.Translation(tuple(c)) @ Matrix.Rotation(turn, 4, ax) @ Matrix.Translation(tuple(-c))
              @ Matrix.Translation((0, 0, dz_cm * cmu)) @ Matrix.Translation(tuple(b_)) @ Matrix.Scale(s_, 4)
              @ Matrix.Translation(tuple(-b_)))
        for o in parts.values():
            cp = o.copy()
            sc.collection.objects.link(cp)
            cp.matrix_world = Mx @ o.matrix_world


def _part_colours(sc, parts, path, log):
    """Median sRGB hex per part seen in the hero (camera-facing vertices), plus the lit side of the stem."""
    from bpy_extras.object_utils import world_to_camera_view
    img = fc.load_png(path)
    S = img.shape[0]
    cam = sc.camera
    res = {}
    for k, o in parts.items():
        cols = []
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            n = (o.matrix_world.to_3x3() @ v.normal).normalized()
            if n.dot((cam.location - w).normalized()) < 0.35:
                continue
            c = world_to_camera_view(sc, cam, w)
            x, y = int(c.x * S), int(c.y * S)
            if 0 <= x < S and 0 <= y < S:
                cols.append(img[y, x, :3])
        if not cols:
            continue
        cols = np.array(cols)
        lum = cols @ np.array([0.2126, 0.7152, 0.0722])
        hx = lambda c: "#%02X%02X%02X" % tuple(int(round(x * 255)) for x in np.clip(c, 0, 1))
        res[k] = {"median": hx(np.median(cols, 0)), "lit_q75": hx(np.median(cols[lum >= np.percentile(lum, 75)], 0)), "n": len(cols)}
    log("hero colours", json.dumps(res))
    return res


def _hero_extra(sc, parts, LK, log):
    """Hero-only options (round 1, dung cannon critics), all off by default [p]:
    hero_engine "cycles": path-traced hero so a clear (glass_clear) stalk refracts the real scene behind it (EEVEE's
      screen-traced refraction fell back to the sky probe and read milky); hero_samples.
    hero_key: [energy, angle_deg, hex] replaces the day sun's strength, softness and colour (small hard neutral key).
    hero_rim: [energy, size x height]: an area light behind and above, so clear parts glow at their rims."""
    sun = bpy.data.objects.get("SUN")
    if LK.get("hero_key") and sun:
        e, ang, col = LK["hero_key"]
        sun.data.energy, sun.data.angle, sun.data.color = e, math.radians(ang), tuple(fc.hexc(col))
    if LK.get("hero_rim"):
        pts = np.array([tuple(o.matrix_world @ v.co) for o in parts.values() for v in o.data.vertices])
        lo, hi = pts.min(0), pts.max(0)
        h_ = float(hi[2] - lo[2])
        ctr = Vector(((lo + hi) / 2).tolist())
        ld = bpy.data.lights.new("RIM", "AREA")
        ld.energy, ld.size = LK["hero_rim"][0], LK["hero_rim"][1] * h_
        ob = bpy.data.objects.new("RIM", ld)
        sc.collection.objects.link(ob)
        ob.location = ctr + Vector((0.6 * h_, 2.2 * h_, 1.2 * h_))
        ob.rotation_euler = (ctr - ob.location).to_track_quat("-Z", "Y").to_euler()
    if LK.get("hero_under_fill"):
        # [energy, hex]: a soft shadowless light from low in front, standing in for the bright litter bounce, so a pale
        # hymenium reads pale and bright in the hero, not grey-olive in the cap's shade (Pacific golden round 2 myco:
        # S7 "paler and brighter than the pileus") [p]; off by default
        e, col = LK["hero_under_fill"]
        ld = bpy.data.lights.new("HERO_UNDER_FILL", "SUN")
        ld.energy, ld.color, ld.angle, ld.use_shadow = e, tuple(fc.hexc(col)), math.radians(40), False
        ob = bpy.data.objects.new("HERO_UNDER_FILL", ld)
        sc.collection.objects.link(ob)
        ob.rotation_euler = (-Vector((0.2, -0.55, -0.8)).normalized()).to_track_quat("-Z", "Y").to_euler()
    if LK.get("hero_engine") == "cycles":
        sc.render.engine = "CYCLES"
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences
            pr.compute_device_type = "METAL"
            pr.get_devices()
            for d in pr.devices:
                d.use = True
            sc.cycles.device = "GPU"
        except Exception as e_:   # CPU fallback
            log("cycles GPU not available, CPU:", e_)
        sc.cycles.samples = LK.get("hero_samples", 128)
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces, sc.cycles.transmission_bounces, sc.cycles.transparent_max_bounces = 12, 12, 12
        sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
        sc.view_settings.view_transform = "AgX" if LK.get("hero_agx") else sc.view_settings.view_transform
        log("hero engine cycles, samples", sc.cycles.samples, "device", sc.cycles.device)


def render_hero(parts, OUT, SP, plan, ref, log):
    """hero_1024.png: day light, near side-on, in a forest-floor bed with shallow focus; hero_vs_ref.png: the hero beside
    the reference photo (scaled to the same height)."""
    sc = bpy.context.scene
    _back_plug(parts, plan, log)
    _stills_disp(parts, OUT, SP, plan, log)
    _stem_fuzz(parts, plan, log)
    _stem_cords(parts, plan, log)
    _flaps(parts, plan, log)
    _teeth(parts, OUT, SP, plan, log)
    _droplets(parts, plan, log)
    _setup(sc)
    _camera(sc, parts, HERO_PITCH)
    _lights(sc, _sky(LIGHTS["day"], plan, "day"))
    _apply(parts, OUT, SP, plan, "day", hero=True)
    yaw = plan.get("look", {}).get("hero_yaw")
    if yaw:   # turn the fruit body in the hero only (e.g. a wood species: stem side toward the log behind) [p]
        for o in parts.values():
            o.rotation_euler[2] = math.radians(yaw)
        bpy.context.view_layer.update()
    _hero_set(sc, parts, plan.get("cm_per_unit") or 7.8, plan)
    _glint(sc, plan, LIGHTS["day"], hero=True)
    _hero_extra(sc, parts, plan.get("look", {}), log)
    raw = os.path.join(OUT, "stills", f"{SP}_hero_raw.png")
    sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    _part_colours(sc, parts, raw, log)
    h = fc.load_png(raw)
    os.remove(raw)
    S = h.shape[0]
    al = h[:, :, 3:4]
    hero = h[:, :, :3] * al + np.array(HERO_BG) * (1 - al)
    gr = plan.get("look", {}).get("hero_grain", 0.0)
    if gr:   # slight sensor grain (round 1 dung cannon realism) [p]
        nz_ = np.random.RandomState(5).normal(0, gr, hero.shape[:2] + (1,))
        if plan.get("look", {}).get("hero_grain_lum"):   # round 2: stronger in the shadows, as a sensor [p]
            nz_ = nz_ * (1.6 - 1.2 * (hero @ np.array([0.2126, 0.7152, 0.0722])))[:, :, None]
        hero = np.clip(hero + nz_, 0, 1)
    fc.save_png(os.path.join(OUT, "hero_1024.png"), hero.reshape(-1, 3), S, S)
    img = bpy.data.images.load(ref, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    w0, h0 = img.size
    nw = round(w0 * S / h0)
    img.scale(nw, S)
    px = np.empty(nw * S * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    gap = np.ones((S, 16, 3), np.float32)
    both = np.concatenate([hero, gap, px.reshape(S, nw, 4)[:, :, :3]], 1)
    fc.save_png(os.path.join(OUT, "hero_vs_ref.png"), both.reshape(-1, 3), both.shape[1], S)
    log("hero", os.path.join(OUT, "hero_1024.png"), "vs", os.path.basename(ref))
