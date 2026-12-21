"use client";

import { create } from "zustand";
import { Download, Loader2, Sparkles } from "lucide-react";
import { Section } from "@/components/ui/controls";
import { renderUnavailable, renderWithBlender, type BlenderRender } from "@/lib/blenderRender";
import { useObjectStore } from "@/store/objects";
import { useViewerStore } from "@/store/viewer";

/** Kept outside the panel, so switching tabs mid-render loses nothing. */
const useRender = create<{
  progress: string | null;
  error: string | null;
  result: (BlenderRender & { sceneId: string }) | null;
}>(() => ({ progress: null, error: null, result: null }));

async function run(sceneId: string) {
  useRender.setState({ progress: "Starting…", error: null });
  try {
    const result = await renderWithBlender((progress) => useRender.setState({ progress }));
    useRender.getState().result?.images.forEach((i) => URL.revokeObjectURL(i.url));
    useRender.setState({ result: { ...result, sceneId } });
  } catch (e) {
    useRender.setState({ error: e instanceof Error ? e.message : String(e) });
  } finally {
    useRender.setState({ progress: null });
  }
}

/** A Blender (Cycles) render of the room with the furniture as it stands on screen. */
export default function RenderSection() {
  const sceneId = useViewerStore((s) => s.sceneId);
  const count = useObjectStore((s) => s.objects.filter((o) => o.visible).length);
  const { progress, error, result } = useRender();
  const why = renderUnavailable(sceneId);
  const shown = result?.sceneId === sceneId ? result : null;

  return (
    <Section title="Blender render">
      <button
        type="button"
        onClick={() => void run(sceneId)}
        disabled={!!progress || !!why}
        className="flex w-full items-center justify-center gap-2 rounded-md bg-zinc-800 px-3 py-2 text-sm text-zinc-200 transition-colors hover:bg-zinc-700 disabled:cursor-not-allowed disabled:text-zinc-500"
      >
        {progress ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <Sparkles className="size-4" aria-hidden />}
        Render room + {count} object{count === 1 ? "" : "s"}
      </button>
      {why ? (
        <p className="text-xs text-zinc-500">{why}</p>
      ) : (
        <p className="text-xs text-zinc-500">About 30 s. Furniture is rendered where it stands now, without checks.</p>
      )}
      {progress && <p className="text-xs text-zinc-400" aria-live="polite">{progress}</p>}
      {error && <p className="text-xs text-rose-400">{error}</p>}
      {shown && (
        <div className="space-y-2">
          <p className="text-xs text-zinc-400">
            {shown.objects} object{shown.objects === 1 ? "" : "s"} · {Math.round(shown.seconds)} s
            {shown.skipped > 0 && ` · ${shown.skipped} without a 3D model left out`}
          </p>
          {shown.images.map((image) => (
            <figure key={image.url} className="space-y-1">
              <a href={image.url} target="_blank" rel="noreferrer" title="Open full size">
                {/* eslint-disable-next-line @next/next/no-img-element -- a blob URL, not an optimizable asset */}
                <img
                  src={image.url}
                  alt={`Blender render, ${image.label}`}
                  className="w-full rounded-md border border-zinc-800 bg-zinc-100"
                />
              </a>
              <figcaption className="flex items-center justify-between text-[11px] text-zinc-400">
                {image.label}
                <a
                  href={image.url}
                  download={`blender_${image.label.toLowerCase().replace(/\s+/g, "_")}.png`}
                  className="flex items-center gap-1 rounded bg-zinc-800 px-2 py-0.5 text-zinc-300 hover:bg-zinc-700"
                >
                  <Download className="size-3" aria-hidden />
                  PNG
                </a>
              </figcaption>
            </figure>
          ))}
        </div>
      )}
    </Section>
  );
}
