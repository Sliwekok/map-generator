// Painting limited to selected rectangles / ellipses. When the brush, scatter brush or eraser is
// used while rectangles or ellipses are selected, their shapes are copied (as they are at that
// moment) into the stroke as a clip region: paint, stamps and eraser passes land only inside.
// Pure helpers - no store / DOM access.

import type { ClipShape, MapContent, MapElement, ShapeElement } from "@/lib/types";
import type { Box, Pt } from "./geometry";

type M = ClipShape["m"];

/** Most shapes one stroke can be limited to (their union). */
export const MAX_CLIP_SHAPES = 16;

const r3 = (n: number) => Math.round(n * 1000) / 1000;
const r1 = (n: number) => Math.round(n * 10) / 10;

/** Applies the matrix to a point of the shape's own w × h box. */
const apply = (m: M, u: number, v: number): Pt => ({ x: m[0] * u + m[2] * v + m[4], y: m[1] * u + m[3] * v + m[5] });

/** A matrix from where the origin and the two unit vectors land. */
function fromPoints(o: Pt, ex: Pt, ey: Pt): M {
  return [r3(ex.x - o.x), r3(ex.y - o.y), r3(ey.x - o.x), r3(ey.y - o.y), r1(o.x), r1(o.y)];
}

/** Maps a point of an element's own (un-rotated, un-flipped) box onto the map. */
export function fromLocal(el: MapElement, u: number, v: number): Pt {
  const cx = el.width / 2;
  const cy = el.height / 2;
  const x = el.flipX ? el.width - u : u;
  const y = el.flipY ? el.height - v : v;
  if (!el.rotation) return { x: el.x + x, y: el.y + y };
  const a = (el.rotation * Math.PI) / 180;
  const c = Math.cos(a), s = Math.sin(a);
  const dx = x - cx, dy = y - cy;
  return { x: el.x + cx + dx * c - dy * s, y: el.y + cy + dx * s + dy * c };
}

/** Re-maps every shape through an affine point transform (given as a function). */
export function mapClips(clips: ClipShape[], f: (p: Pt) => Pt): ClipShape[] {
  return clips.map((c) => {
    const o = f(apply(c.m, 0, 0));
    const ex = f(apply(c.m, 1, 0));
    const ey = f(apply(c.m, 0, 1));
    return { ...c, m: fromPoints(o, ex, ey) };
  });
}

const isShape = (el: MapElement | undefined): el is ShapeElement => el?.type === "rect" || el?.type === "ellipse";

/**
 * The selected rectangles / ellipses as a clip region in map coordinates, or null when none is
 * selected. Uses the shapes' outlines (fill or not), corner radius included.
 */
export function clipFromSelection(doc: MapContent | null, selection: string[]): ClipShape[] | null {
  if (!doc || !selection.length) return null;
  const ids = new Set(selection);
  const out: ClipShape[] = [];
  for (const el of doc.elements) {
    if (!ids.has(el.id) || !isShape(el) || el.width < 1 || el.height < 1) continue;
    const o = fromLocal(el, 0, 0);
    const m = fromPoints(o, fromLocal(el, 1, 0), fromLocal(el, 0, 1));
    const r = el.type === "rect" && el.radius ? Math.min(el.radius, el.width / 2, el.height / 2) : 0;
    out.push({ shape: el.type, w: r1(el.width), h: r1(el.height), ...(r > 0 ? { r: r1(r) } : {}), m });
    if (out.length >= MAX_CLIP_SHAPES) break;
  }
  return out.length ? out : null;
}

/** Ids of the selected rectangles / ellipses (what limits the brush). */
export function clipShapeIds(doc: MapContent | null, selection: string[]): string[] {
  if (!doc || !selection.length) return [];
  const byId = new Map(doc.elements.map((e) => [e.id, e]));
  return selection.filter((id) => isShape(byId.get(id)));
}

/** Map-space clip region expressed in an element's local coordinates. */
export function localizeClips(clips: ClipShape[], toLocal: (p: Pt) => Pt): ClipShape[] {
  return mapClips(clips, toLocal);
}

export const shiftClips = (clips: ClipShape[], dx: number, dy: number): ClipShape[] =>
  dx || dy ? clips.map((c) => ({ ...c, m: [c.m[0], c.m[1], c.m[2], c.m[3], r1(c.m[4] + dx), r1(c.m[5] + dy)] as M })) : clips;

/** Scales the region by kx / ky along the element's axes (resizing a painted element). */
export const scaleClips = (clips: ClipShape[], kx: number, ky: number): ClipShape[] =>
  clips.map((c) => ({ ...c, m: [r3(c.m[0] * kx), r3(c.m[1] * ky), r3(c.m[2] * kx), r3(c.m[3] * ky), r1(c.m[4] * kx), r1(c.m[5] * ky)] as M }));

/** Is the point inside one shape? */
function insideOne(c: ClipShape, x: number, y: number): boolean {
  const [a, b, cc, d, e, f] = c.m;
  const det = a * d - b * cc;
  if (!det) return false;
  const px = x - e, py = y - f;
  const u = (d * px - cc * py) / det;
  const v = (-b * px + a * py) / det;
  if (c.shape === "ellipse") {
    const nx = (u - c.w / 2) / (c.w / 2);
    const ny = (v - c.h / 2) / (c.h / 2);
    return nx * nx + ny * ny <= 1;
  }
  if (u < 0 || v < 0 || u > c.w || v > c.h) return false;
  const r = c.r ?? 0;
  if (r <= 0) return true;
  // Rounded corners: outside the quarter circle in a corner square = outside.
  const qx = u < r ? r - u : u > c.w - r ? u - (c.w - r) : 0;
  const qy = v < r ? r - v : v > c.h - r ? v - (c.h - r) : 0;
  return qx * qx + qy * qy <= r * r;
}

/** Is the point inside the region (the union of its shapes)? No region = everywhere. */
export function inClip(clips: ClipShape[] | undefined, x: number, y: number): boolean {
  return !clips?.length || clips.some((c) => insideOne(c, x, y));
}

/** Bounding box of the region. */
export function clipBox(clips: ClipShape[]): Box {
  let x1 = Infinity, y1 = Infinity, x2 = -Infinity, y2 = -Infinity;
  for (const c of clips) {
    const [a, b, cc, d] = c.m;
    const ctr = apply(c.m, c.w / 2, c.h / 2);
    // Half extents of the transformed box (an ellipse fits exactly the same way).
    const ex = c.shape === "ellipse" ? Math.hypot((a * c.w) / 2, (cc * c.h) / 2) : (Math.abs(a * c.w) + Math.abs(cc * c.h)) / 2;
    const ey = c.shape === "ellipse" ? Math.hypot((b * c.w) / 2, (d * c.h) / 2) : (Math.abs(b * c.w) + Math.abs(d * c.h)) / 2;
    x1 = Math.min(x1, ctr.x - ex);
    y1 = Math.min(y1, ctr.y - ey);
    x2 = Math.max(x2, ctr.x + ex);
    y2 = Math.max(y2, ctr.y + ey);
  }
  return { x: x1, y: y1, width: Math.max(0, x2 - x1), height: Math.max(0, y2 - y1) };
}

/** Same region (within rounding)? Missing on both sides counts as equal. */
export function sameClips(a: ClipShape[] | undefined, b: ClipShape[] | undefined): boolean {
  if (!a?.length || !b?.length) return !a?.length && !b?.length;
  if (a.length !== b.length) return false;
  const near = (x: number, y: number, tol: number) => Math.abs(x - y) <= tol;
  return a.every((c, i) => {
    const o = b[i];
    return (
      c.shape === o.shape &&
      near(c.w, o.w, 0.2) &&
      near(c.h, o.h, 0.2) &&
      near(c.r ?? 0, o.r ?? 0, 0.2) &&
      c.m.every((v, k) => near(v, o.m[k], k < 4 ? 0.002 : 0.3))
    );
  });
}

/** SVG `transform` of one shape. */
export const clipTransform = (c: ClipShape) => `matrix(${c.m.join(" ")})`;

/** Cleans a stored clip region (map data from anywhere). Undefined when nothing usable is left. */
export function sanitizeClips(raw: unknown): ClipShape[] | undefined {
  if (!Array.isArray(raw)) return undefined;
  const BIG = 100000; // same bound as element coordinates in the map sanitiser
  const out: ClipShape[] = [];
  for (const c of raw.slice(0, MAX_CLIP_SHAPES)) {
    if (!c || typeof c !== "object") continue;
    const r = c as Record<string, unknown>;
    if (r.shape !== "rect" && r.shape !== "ellipse") continue;
    const w = Number(r.w), h = Number(r.h);
    if (!Number.isFinite(w) || !Number.isFinite(h) || w < 1 || h < 1 || w > BIG || h > BIG) continue;
    if (!Array.isArray(r.m) || r.m.length !== 6) continue;
    const m = r.m.map(Number);
    if (!m.every((v) => Number.isFinite(v) && Math.abs(v) <= BIG)) continue;
    // A collapsed matrix has no inside.
    if (Math.abs(m[0] * m[3] - m[1] * m[2]) < 1e-6) continue;
    const rad = Number(r.r);
    const shape: ClipShape = { shape: r.shape, w, h, m: m as M };
    if (r.shape === "rect" && Number.isFinite(rad) && rad > 0) shape.r = Math.min(rad, w / 2, h / 2);
    out.push(shape);
  }
  return out.length ? out : undefined;
}
