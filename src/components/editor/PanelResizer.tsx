"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useI18n } from "@/lib/i18n";
import { cx } from "@/components/ui/controls";

export type PanelSide = "left" | "right";

const KEY = "mf_panel_widths";
/** Default width (= the old fixed `w-72`). */
export const PANEL_DEFAULT = 288;
const PANEL_MIN = 220;
const PANEL_MAX = 720;
/** Never let one panel eat more than this share of the window, so the canvas stays usable. */
const MAX_SHARE = 0.45;

function readAll(): Partial<Record<PanelSide, number>> {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? "{}");
    return v && typeof v === "object" ? v : {};
  } catch {
    return {};
  }
}

function clamp(w: number) {
  const cap = typeof window === "undefined" ? PANEL_MAX : Math.min(PANEL_MAX, Math.max(PANEL_MIN, window.innerWidth * MAX_SHARE));
  return Math.round(Math.min(cap, Math.max(PANEL_MIN, w)));
}

/** Width of an editor side panel, remembered in this browser. */
export function usePanelWidth(side: PanelSide) {
  const [width, setWidthRaw] = useState(() => {
    const v = readAll()[side];
    return typeof v === "number" && Number.isFinite(v) ? clamp(v) : PANEL_DEFAULT;
  });
  const setWidth = useCallback(
    (w: number, persist = true) => {
      const next = clamp(w);
      setWidthRaw(next);
      if (!persist) return;
      try {
        localStorage.setItem(KEY, JSON.stringify({ ...readAll(), [side]: next }));
      } catch {
        /* private mode etc. - width just isn't remembered */
      }
    },
    [side],
  );
  // Shrinking the window pulls a wide panel back in.
  useEffect(() => {
    const onResize = () => setWidthRaw((w) => clamp(w));
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);
  return [width, setWidth] as const;
}

/**
 * Drag handle on the inner edge of a side panel. Drag to resize, double-click to reset,
 * arrow keys when focused (Shift = bigger steps).
 */
export function PanelResizer({ side, width, onChange }: { side: PanelSide; width: number; onChange: (w: number, persist?: boolean) => void }) {
  const { t } = useI18n();
  const drag = useRef<{ x: number; w: number; last: number } | null>(null);
  const [active, setActive] = useState(false);
  // Moving right widens the left panel and narrows the right one.
  const dir = side === "left" ? 1 : -1;

  const end = () => {
    if (!drag.current) return;
    onChange(drag.current.last);
    drag.current = null;
    setActive(false);
    document.body.style.cursor = "";
    document.body.style.userSelect = "";
  };

  return (
    <div
      role="separator"
      aria-orientation="vertical"
      aria-valuenow={width}
      aria-label={t("editor.panels.resize")}
      title={t("editor.panels.resize")}
      tabIndex={0}
      data-testid={`panel-resizer-${side}`}
      onPointerDown={(e) => {
        if (e.button !== 0) return;
        e.preventDefault();
        e.currentTarget.setPointerCapture(e.pointerId);
        drag.current = { x: e.clientX, w: width, last: width };
        setActive(true);
        document.body.style.cursor = "col-resize";
        document.body.style.userSelect = "none";
      }}
      onPointerMove={(e) => {
        const d = drag.current;
        if (!d) return;
        d.last = clamp(d.w + (e.clientX - d.x) * dir);
        onChange(d.last, false);
      }}
      onPointerUp={end}
      onPointerCancel={end}
      onLostPointerCapture={end}
      onDoubleClick={() => onChange(PANEL_DEFAULT)}
      onKeyDown={(e) => {
        const step = e.shiftKey ? 64 : 16;
        if (e.key === "ArrowLeft") onChange(width - step * dir);
        else if (e.key === "ArrowRight") onChange(width + step * dir);
        else if (e.key === "Home") onChange(PANEL_DEFAULT);
        else return;
        e.preventDefault();
      }}
      className={cx(
        "group absolute inset-y-0 z-20 w-2 cursor-col-resize touch-none outline-none",
        side === "left" ? "-right-1" : "-left-1",
      )}
    >
      <div
        className={cx(
          "mx-auto h-full w-0.5 transition-colors",
          active ? "bg-amber-500" : "bg-transparent group-hover:bg-amber-500/70 group-focus-visible:bg-amber-500",
        )}
      />
    </div>
  );
}
