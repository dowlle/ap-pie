import { isScalar, isSeq, parseDocument } from "yaml";
import { identify } from "../lib/ctrEditions";
import type { ParsedTemplate } from "../api";
import { importYaml, type ImportedYaml } from "../lib/yamlImport";

type ParseRequest = {
  text: string;
  schema: ParsedTemplate;
  pinCtr?: boolean;
};

export type ParseResponse =
  | { ok: true; parsed: ImportedYaml; pinned?: string }
  | { ok: false; message: string };

self.onmessage = (event: MessageEvent<ParseRequest>) => {
  const { text, schema } = event.data;
  const document = parseDocument(text);
  if (document.errors.length > 0) {
    self.postMessage({
      ok: false,
      message: document.errors[0]?.message.split(" at line")[0]
        || "Fix the YAML syntax to resume syncing.",
    } satisfies ParseResponse);
    return;
  }

  const parsed = importYaml(text, schema);
  let pinned: string | undefined;
  if (event.data.pinCtr && parsed?.game === schema.game && Array.isArray(parsed.values.custom_tracks)) {
    // Rewrite only the short keys in the outgoing copy. Preserve comments,
    // advanced settings and existing descriptors verbatim in the editor.
    const sequence = document.getIn([schema.game, "custom_tracks"]);
    const tracks = parsed.values.custom_tracks;
    if (tracks.length > 132) {
      self.postMessage({ok:false, message:"Reduce the CTR custom track pool to 132 tracks before exporting."} satisfies ParseResponse);
      return;
    }
    let result = text;
    for (let i = tracks.length - 1; i >= 0; --i) {
      if (typeof tracks[i] !== "string") continue;
      const edition = identify(tracks[i]);
      if (!edition) continue;
      const node = isSeq(sequence) ? sequence.items[i] : null;
      if (!isScalar(node) || !node.range || node.anchor || node.tag ||
          node.type === "BLOCK_FOLDED" || node.type === "BLOCK_LITERAL") {
        self.postMessage({ok:false, message:"Write each CTR track key directly in the custom_tracks list so the builder can pin its files."} satisfies ParseResponse);
        return;
      }
      result = result.slice(0,node.range[0]) + JSON.stringify(edition.descriptor) + result.slice(node.range[1]);
    }
    if (result !== text) pinned = result;
  }
  self.postMessage(parsed
    ? { ok: true, parsed, pinned }
    : {
        ok: false,
        message: "The document needs a name, game and option mapping before it can sync.",
      } satisfies ParseResponse);
};
