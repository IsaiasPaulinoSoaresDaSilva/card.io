"use client";

import { Eye, EyeOff, Loader2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { useT } from "@/lib/useT";
import { cn } from "@/lib/utils";

let csInitialized = false;

/**
 * Cornerstone.js stack viewer. Streams instances via presigned URLs (wadouri).
 * Zoom = mouse wheel / drag; pan = right-drag. The AI overlay is a placeholder
 * heatmap layer (real Grad-CAM/attention maps arrive with the model in M3).
 */
export function DicomViewer({ seriesId }: { seriesId: string }) {
  const t = useT();
  const elementRef = useRef<HTMLDivElement>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [overlay, setOverlay] = useState(false);

  useEffect(() => {
    let renderingEngine: any;
    let cancelled = false;

    async function run() {
      try {
        const csCore: any = await import("@cornerstonejs/core");
        const dilMod: any = await import("@cornerstonejs/dicom-image-loader");
        const dil = dilMod.default ?? dilMod;
        const dicomParser = (await import("dicom-parser")).default;

        if (!csInitialized) {
          await csCore.init();

          // Wire the loader to THIS core instance, then register the wadouri
          // scheme. Without explicit registration the v1.86 UMD bundle leaves
          // the RenderingEngine with "no image loader for imageId".
          if (dil.external) {
            dil.external.cornerstone = csCore;
            dil.external.dicomParser = dicomParser;
          }
          dil.configure?.({
            useWebWorkers: false,
            decodeConfig: { convertFloatPixelDataToInt: false },
          });
          dil.init?.({ maxWebWorkers: 0 });

          const register = csCore.imageLoader?.registerImageLoader ?? csCore.registerImageLoader;
          if (dil.wadouri?.loadImage) {
            register("wadouri", dil.wadouri.loadImage);
            if (dil.wadors?.loadImage) register("wadors", dil.wadors.loadImage);
          }
          csInitialized = true;
        }

        const { instances } = await api.seriesInstances(seriesId);
        if (cancelled || !elementRef.current) return;
        if (instances.length === 0) {
          setError("no_instances");
          setLoading(false);
          return;
        }

        const imageIds = instances.map((i) => `wadouri:${i.url}`);
        const engineId = `engine-${seriesId}`;
        const viewportId = `vp-${seriesId}`;
        renderingEngine = new csCore.RenderingEngine(engineId);
        renderingEngine.enableElement({
          viewportId,
          element: elementRef.current,
          type: csCore.Enums.ViewportType.STACK,
        });
        const viewport = renderingEngine.getViewport(viewportId) as any;
        await viewport.setStack(imageIds, Math.floor(imageIds.length / 2));
        viewport.render();
        setLoading(false);
      } catch (e) {
        setError((e as Error).message);
        setLoading(false);
      }
    }

    run();
    return () => {
      cancelled = true;
      try {
        renderingEngine?.destroy();
      } catch {
        /* noop */
      }
    };
  }, [seriesId]);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-muted">{t("study.viewer")}</h3>
        <button
          onClick={() => setOverlay((v) => !v)}
          className={cn("btn-ghost text-xs", overlay && "border-accent text-accent")}
        >
          {overlay ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
          {t("study.aiOverlay")}
        </button>
      </div>

      <div className="relative aspect-square w-full overflow-hidden rounded-xl border border-border bg-black">
        <div ref={elementRef} className="h-full w-full" />
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center text-muted">
            <Loader2 className="h-6 w-6 animate-spin" />
          </div>
        )}
        {error && (
          <div className="absolute inset-0 flex items-center justify-center p-4 text-center text-xs text-danger">
            {error === "no_instances" ? "No instances" : `Viewer error: ${error}`}
          </div>
        )}
        {overlay && !loading && !error && (
          <div
            className="pointer-events-none absolute inset-0"
            style={{
              background:
                "radial-gradient(40% 40% at 55% 45%, rgba(244,63,94,0.45), transparent 70%)",
              mixBlendMode: "screen",
            }}
          />
        )}
      </div>
      <p className="text-[10px] text-muted">
        {t("disclaimer.short")}
      </p>
    </div>
  );
}
