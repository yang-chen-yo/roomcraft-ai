import { getCatalogItem } from "@/lib/objectCatalog";
import { getScene } from "@/lib/sceneCatalog";
import { useObjectStore } from "@/store/objects";
import { ensureGeneratedAsset, ensurePlacementRoom, errorText } from "@/store/placementChat";
import { useViewerStore } from "@/store/viewer";

const API = "/api/module-c";
const POLL_MS = 1000;

export type BlenderImage = { label: string; url: string };
export type BlenderRender = { images: BlenderImage[]; objects: number; skipped: number; seconds: number };

const LABELS: Record<string, string> = { "3d_cutaway": "3D view", top: "Top view" };

/** Why the room on screen can't be rendered, or null when it can. */
export function renderUnavailable(sceneId: string): string | null {
  const scene = getScene(sceneId);
  if (scene.local) return "Blender needs the room's colors, which stay in your browser for your own rooms.";
  if (!scene.placementRoom) return "This scan has no placement room, so Blender can't render it.";
  return null;
}

/**
 * Module C renders the room with every visible piece of furniture as it stands on screen:
 * nothing is checked or moved. Takes the GPU lock, so it waits for other GPU jobs.
 */
export async function renderWithBlender(onProgress: (text: string) => void): Promise<BlenderRender> {
  const { sceneId, sceneOffset } = useViewerStore.getState();
  const why = renderUnavailable(sceneId);
  if (why) throw new Error(why);
  if (!sceneOffset) throw new Error("The room is still loading.");
  const scene = getScene(sceneId);
  const room = scene.placementRoom!;

  onProgress("Preparing the room…");
  await ensurePlacementRoom(scene, room, () => onProgress("Preparing the room…"));

  const [ox, oy, oz] = sceneOffset;
  const objects = [];
  let skipped = 0;
  for (const o of useObjectStore.getState().objects) {
    if (!o.visible) continue;
    const item = getCatalogItem(o.catalogId);
    if (!item?.placementAsset) {
      skipped++;
      continue;
    }
    if (item.source.kind === "generated") await ensureGeneratedAsset(item, () => onProgress(`Preparing ${item.name}…`));
    const [wx, wy, wz] = o.position; // base center, viewer frame (x, z, -y) + offset
    objects.push({
      asset: item.placementAsset,
      base_center: [wx - ox, -(wz - oz), wy - oy],
      yaw: o.rotationY,
      // The asset's own x, y (depth), z (height) are the viewer's x, z, y.
      scale: [o.scale[0], o.scale[2], o.scale[1]],
    });
  }

  onProgress("Waiting for Blender…");
  const res = await fetch(`${API}/rooms/${room}/renders`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ objects }),
  });
  if (!res.ok) throw new Error(await errorText(res));
  type Job = {
    id: string;
    status: "queued" | "running" | "succeeded" | "failed";
    error: string | null;
    result: { images: string[]; objects: number; wall_seconds: number } | null;
  };
  let job = (await res.json()) as Job;
  const start = Date.now();
  while (job.status === "queued" || job.status === "running") {
    onProgress(job.status === "queued" ? "Waiting for the GPU…" : `Rendering with Blender… ${Math.round((Date.now() - start) / 1000)} s`);
    await new Promise((r) => setTimeout(r, POLL_MS));
    const poll = await fetch(`${API}/placements/${job.id}`, { cache: "no-store" });
    if (!poll.ok) throw new Error(await errorText(poll));
    job = (await poll.json()) as Job;
  }
  try {
    if (job.status === "failed" || !job.result) throw new Error(job.error ?? "Blender render failed");
    // Kept in the browser, so the server can forget the job now.
    const images = await Promise.all(
      job.result.images.map(async (path) => {
        const file = await fetch(`${API}/placements/${job.id}/files/${path}`, { cache: "no-store" });
        if (!file.ok) throw new Error(await errorText(file));
        const name = path.split("/").pop()!.replace(/\.png$/, "");
        return { label: LABELS[name] ?? name, url: URL.createObjectURL(await file.blob()) };
      }),
    );
    return { images, objects: job.result.objects, skipped, seconds: job.result.wall_seconds };
  } finally {
    void fetch(`${API}/placements/${job.id}`, { method: "DELETE" }).catch(() => undefined);
  }
}
