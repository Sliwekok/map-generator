// Shared types used by both the client (editor) and the server (API / DB).

export type LayerId = "background" | "terrain" | "objects" | "tokens" | "labels";

export const LAYER_ORDER: LayerId[] = ["background", "terrain", "objects", "tokens", "labels"];

export interface LayerState {
  id: LayerId;
  visible: boolean;
  locked: boolean;
}

export type GridStyle = "lines" | "dots";

export interface GridSettings {
  enabled: boolean;
  size: number; // cell size in px
  color: string;
  opacity: number; // 0..1
  lineWidth: number; // px (in map space)
  style: GridStyle;
}

export interface BackgroundSettings {
  color: string;
  pattern: string | null; // pattern id from the asset library, tiled at grid size
  patternScale: number; // multiplier of grid size for one pattern tile
}

/**
 * Colour adjustments of an item (see lib/editor/colors). Offsets, 0 / missing = unchanged.
 * brightness / contrast / saturate: -1..1, hue: -180..180 degrees, grayscale / invert: 0..1.
 */
export interface ElementColorOverwrite {
  brightness?: number;
  contrast?: number;
  saturate?: number;
  hue?: number;
  grayscale?: number;
  invert?: number;
}

interface ElementBase {
  id: string;
  x: number; // top-left of the un-rotated box, map px
  y: number;
  width: number;
  height: number;
  rotation: number; // degrees, around box center
  opacity: number; // 0..1
  layer: LayerId;
  locked?: boolean;
  flipX?: boolean;
  flipY?: boolean;
  /** Name given by the user (item list, context menu). Missing = default name from the asset / type. */
  name?: string;
  /** Colour adjustments (brightness, hue, ...); missing = drawn as is. */
  colors?: ElementColorOverwrite;
}

export interface AssetElement extends ElementBase {
  type: "asset";
  assetId: string; // built-in id, or "u:<uploadId>" for user uploads
  tint?: string; // replaces currentColor in tintable assets
  /** Parts hidden with the eraser (and painted back with its restore mode). The image itself is never changed. */
  mask?: GraphicMask;
}

/**
 * One eraser pass over a graphic: `erase` hides, otherwise it restores what earlier passes
 * hid. Points are the centre line in mask coordinates; `soft` is the feathered edge in px.
 */
export interface MaskOp {
  erase?: true;
  size: number;
  soft?: number;
  points: [number, number][];
}

/**
 * Erased parts of an uploaded image or library graphic. `w` × `h` is the item size the points
 * refer to; the mask is drawn scaled to the current size, so resizing the item keeps it in place.
 */
export interface GraphicMask {
  w: number;
  h: number;
  ops: MaskOp[];
}

export interface ShapeElement extends ElementBase {
  type: "rect" | "ellipse";
  fill: string;
  fillOpacity: number;
  stroke: string;
  strokeWidth: number;
  radius?: number; // rect corner radius
}

export interface TextElement extends ElementBase {
  type: "text";
  text: string;
  fontSize: number;
  color: string;
  fontFamily: "serif" | "sans" | "mono" | "fantasy";
  bold?: boolean;
  italic?: boolean;
  outline?: string | null; // halo/outline color for readability on busy maps
}

export interface PathElement extends ElementBase {
  type: "path";
  // points in element-local px (0..width, 0..height)
  points: [number, number][];
  stroke: string;
  strokeWidth: number;
  closed?: boolean;
  fill?: string | null;
}

/**
 * One brush or eraser pass inside a painted element. Points are the centre line in
 * element-local px; `size` is the full width of the pass. Ops are drawn in order, so an
 * eraser pass only removes paint laid down before it.
 */
export interface BrushOp {
  erase?: true;
  size: number;
  points: [number, number][];
  /** Eraser passes only: the pass erases only inside this region (rectangles / ellipses selected while erasing). */
  clip?: ClipShape[];
}

/**
 * A rectangle or ellipse that limits where paint lands - a copy of a shape that was selected
 * while painting. The shape is drawn in its own `w` × `h` box (`r` = rect corner radius) and
 * placed by the SVG matrix `m` [a b c d e f] into the element's local px.
 */
export interface ClipShape {
  shape: "rect" | "ellipse";
  w: number;
  h: number;
  r?: number;
  m: [number, number, number, number, number, number];
}

/**
 * How a brush stroke is drawn along its centre line. Missing = "solid" (a plain painted band).
 * - dashed / dotted: trails and footpaths
 * - double: two parallel lines with an empty middle (old-map roads)
 * - rail: two rails over cross-ties (ties use `accent`)
 * - fence: a thin line with square posts (posts use `accent`)
 * - cliff: a line with hatching on one side (`flipSide` swaps the side)
 */
export type BrushLine = "solid" | "dashed" | "dotted" | "double" | "rail" | "fence" | "cliff";
export const BRUSH_LINES: BrushLine[] = ["solid", "dashed", "dotted", "double", "rail", "fence", "cliff"];

/**
 * Hand-painted stroke(s): rivers, roads, paths, lava… One element can hold several
 * passes of the same brush (they merge seamlessly, e.g. river forks).
 */
export interface BrushElement extends ElementBase {
  type: "brush";
  ops: BrushOp[];
  color: string; // paint colour; also the fallback when the texture can't be shown
  texture?: string | null; // pattern id from the asset library, or "u:<uploadId>"
  textureSize?: number; // px of one texture tile
  softness?: number; // 0..1 feathered edge (fraction of the brush size)
  edge?: string | null; // colour of the outline along the stroke (river banks, road kerbs)
  edgeWidth?: number; // px on each side of the stroke
  /** Line style; missing = solid. */
  line?: Exclude<BrushLine, "solid">;
  /** Gap multiplier for dashes, dots, ties, posts and hatching (1 = default). */
  spacing?: number;
  /** Second colour: rail ties, fence posts. */
  accent?: string | null;
  /** 0..1 jagged, organic outline (coastlines, cave walls, rubble). Solid strokes only. */
  rough?: number;
  /** Cliff hatching on the other side of the line. */
  flipSide?: true;
  /** Shape of the brush tip; missing = round. Square = a square stamp dragged along the line (solid strokes only). */
  tip?: "square";
  /** Paint shows only inside this region (the union of its shapes); missing = no limit. */
  clip?: ClipShape[];
}

export type MapElement = AssetElement | ShapeElement | TextElement | PathElement | BrushElement;
export type ElementType = MapElement["type"];

/** The editable content of a map (what autosave persists). */
export interface MapContent {
  name: string;
  width: number;
  height: number;
  background: BackgroundSettings;
  grid: GridSettings;
  layers: LayerState[];
  elements: MapElement[];
}

export type MapSource = "local" | "cloud";

export interface MapDoc extends MapContent {
  id: string;
  source: MapSource;
  revision: number;
  createdAt: string;
  updatedAt: string;
}

export interface MapSummary {
  id: string;
  source: MapSource;
  name: string;
  width: number;
  height: number;
  updatedAt: string;
}

export interface UploadInfo {
  id: string; // "u:<id>" form is used in elements; this is the raw id
  name: string;
  contentType: string;
  width: number;
  height: number;
  size: number;
  source: MapSource;
  url: string; // usable in <image href>
  folderId: string | null; // null = root folder
  createdAt: string;
}

export interface FolderInfo {
  id: string;
  name: string;
  parentId: string | null; // null = root folder
  createdAt: string;
  /** Number of direct children (folders + files); sent with folder listings. */
  itemCount?: number;
}

/** Contents of one folder, as returned by GET /api/uploads?folder=… */
export interface FolderListing {
  folder: FolderInfo | null; // null = root
  path: FolderInfo[]; // ancestors from the top, excluding `folder`
  folders: FolderInfo[]; // direct subfolders (with itemCount)
  uploads: UploadInfo[]; // files directly in the folder
  usage: StorageUsage;
}

/** Search results; `known` holds every ancestor folder so paths can be shown. */
export interface FileSearchResult {
  folders: FolderInfo[];
  uploads: UploadInfo[];
  known: FolderInfo[];
  truncated: boolean;
}

export interface StorageUsage {
  files: number;
  bytes: number;
  folders: number;
}

/** One file or folder that was not taken from an upload / archive, with the reason. */
export interface SkippedEntry {
  path: string;
  reason:
    | "not_image"
    | "bad_type"
    | "corrupt"
    | "too_large"
    | "dimensions"
    | "unsafe_svg"
    | "unsafe_path"
    | "too_deep"
    | "encrypted"
    | "compression"
    | "link"
    | "special"
    | "too_many_files";
}

export interface UploadResult {
  uploads: UploadInfo[];
  folders: FolderInfo[];
  skipped: SkippedEntry[];
}

export interface SessionUser {
  id: string;
  email: string;
  name: string;
}

/**
 * Who may use an asset group. Ordered from most to least open; `canUseAccess()` in
 * lib/assets/access.ts decides per user. Add a level here (e.g. "premium") to introduce a new tier.
 */
export type AssetAccess = "free" | "user";
export const ASSET_ACCESS_LEVELS: AssetAccess[] = ["free", "user"];

export type I18nText = { en: string; pl: string };

/** Asset category (assets/categories.json). */
export interface AssetCategoryDef {
  id: string;
  name: I18nText;
  defaultLayer: LayerId;
}
/** Category id from assets/categories.json. */
export type AssetCategory = string;

export interface AssetDef {
  id: string;
  name: I18nText;
  category: AssetCategory;
  group: string; // asset group (folder in assets/)
  viewBox: string; // e.g. "0 0 100 100"
  body: string; // inner SVG markup (validated by the importer, built-in only)
  cells: [number, number]; // default size in grid cells
  layer: LayerId;
  tintable?: boolean; // uses currentColor
  defaultTint?: string;
  tags?: string[]; // extra search words
  hidden?: boolean; // still renders on existing maps, not listed in the library
  premium?: boolean; // group access is not "free"
}

export interface PatternDef {
  id: string;
  name: I18nText;
  group: string;
  size: number; // tile size in its own units (viewBox is 0 0 size size)
  body: string;
  hidden?: boolean;
  premium?: boolean;
}

/** One asset group as the client sees it. */
export interface AssetGroupInfo {
  id: string;
  name: I18nText;
  description?: I18nText;
  access: AssetAccess;
  order: number;
  /** The current user may not use this group - only its body-less catalog is sent. */
  locked: boolean;
  assetCount: number; // listed (non-hidden) assets
  patternCount: number;
}

/** Body-less entry of a locked group, so the UI can show what an account unlocks. */
export interface CatalogItem {
  id: string;
  name: I18nText;
  category: string; // asset category, or "pattern"
  kind: "asset" | "pattern";
  group: string;
}

/** GET /api/assets */
export interface AssetLibrary {
  version: string;
  categories: AssetCategoryDef[];
  groups: AssetGroupInfo[];
  assets: AssetDef[];
  patterns: PatternDef[];
  locked: CatalogItem[];
}
