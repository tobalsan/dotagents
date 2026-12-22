import { FooterComponent } from "@earendil-works/pi-coding-agent";

// Shows context usage as "340k/1.0M" instead of "34.0%/1.0M" in the built-in footer.
// Pi has no setting for this, so the extension rewrites the rendered stats line.

type FooterInternals = {
	render(width: number): string[];
	getSessionStats(): { contextUsage?: { tokens: number | null } };
};

const ORIGINAL = Symbol.for("context-tokens-footer.render");

function formatTokens(count: number): string {
	if (count < 1_000) return String(count);
	if (count < 10_000) return `${(count / 1_000).toFixed(1)}k`;
	if (count < 1_000_000) return `${Math.round(count / 1_000)}k`;
	return `${(count / 1_000_000).toFixed(1)}M`;
}

export default function () {
	const proto = FooterComponent.prototype as unknown as FooterInternals & { [ORIGINAL]?: FooterInternals["render"] };
	// Keep the first original so that /reload does not stack wrappers.
	const original = (proto[ORIGINAL] ??= proto.render);

	proto.render = function (this: FooterInternals, width: number) {
		const lines = original.call(this, width);
		const tokens = this.getSessionStats().contextUsage?.tokens;
		if (tokens == null) return lines;
		const count = formatTokens(tokens);
		// Add the removed characters to the padding so that the model name stays right-aligned.
		lines[1] = lines[1].replace(
			/(\d+\.\d%)(\/.*?)( {2,}|$)/,
			(_match, percent: string, rest: string, padding: string) =>
				count + rest + (padding && padding + " ".repeat(Math.max(0, percent.length - count.length))),
		);
		return lines;
	};
}
