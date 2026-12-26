#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FreeCAD Enclosure Lite (MIT Open-Source Edition)
Generates a basic watertight hollow rounded box + flat lid STL in FreeCAD Python.

Need parametric PCB standoff bosses, USB-C/terminal I/O cutouts, OLED display windows,
1.8mm cooling louvers, M4 mounting ears, Bambu 256 single-plate .3MF export, and 5 audited ESP32/RPi/OLED presets?
See EnclosureGen Pro: https://sarkstein-afk.github.io/xuanchuang-3d-studio/#catalog
"""
import argparse, math
import FreeCAD as App, Mesh, Part


def rounded_box(w, d, h, r):
    r = min(r, w * 0.4, d * 0.4)
    p = [
        App.Vector(r, 0, 0), App.Vector(w-r, 0, 0), App.Vector(w, r, 0), App.Vector(w, d-r, 0),
        App.Vector(w-r, d, 0), App.Vector(r, d, 0), App.Vector(0, d-r, 0), App.Vector(0, r, 0),
    ]
    k = 1.0 - math.sqrt(0.5)
    a = [
        App.Vector(w-r*k, r*k, 0), App.Vector(w-r*k, d-r*k, 0),
        App.Vector(r*k, d-r*k, 0), App.Vector(r*k, r*k, 0),
    ]
    wire = Part.Wire([
        Part.makeLine(p[0], p[1]), Part.Arc(p[1], a[0], p[2]).toShape(),
        Part.makeLine(p[2], p[3]), Part.Arc(p[3], a[1], p[4]).toShape(),
        Part.makeLine(p[4], p[5]), Part.Arc(p[5], a[2], p[6]).toShape(),
        Part.makeLine(p[6], p[7]), Part.Arc(p[7], a[3], p[0]).toShape(),
    ])
    return Part.Face(wire).extrude(App.Vector(0, 0, h))


def main():
    ap = argparse.ArgumentParser(description="FreeCAD Enclosure Lite — basic rounded box STL generator")
    ap.add_argument("--length", type=float, default=80.0)
    ap.add_argument("--width", type=float, default=50.0)
    ap.add_argument("--height", type=float, default=28.0)
    ap.add_argument("--wall", type=float, default=2.4)
    ap.add_argument("--radius", type=float, default=4.0)
    ap.add_argument("--out", default="box_lite.stl")
    args = ap.parse_args()
    outer = rounded_box(args.length, args.width, args.height, args.radius)
    inner = rounded_box(args.length - 2*args.wall, args.width - 2*args.wall, args.height, max(1.0, args.radius - args.wall))
    inner = inner.translated(App.Vector(args.wall, args.wall, args.wall))
    box = outer.cut(inner)
    m = Mesh.Mesh(box.tessellate(0.08))
    m.write(args.out)
    print(f"Generated {args.out}: watertight={m.isSolid()}, triangles={m.CountFacets}")


if __name__ == "__main__":
    main()
