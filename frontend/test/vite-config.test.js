import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import path from "node:path"
import { fileURLToPath } from "node:url"
import test from "node:test"

const frontendDirectory = path.resolve(
	path.dirname(fileURLToPath(import.meta.url)),
	".."
)

test("Vite config loads without hanging at the Windows drive root", () => {
	const result = spawnSync(
		process.execPath,
		[
			"--input-type=module",
			"-e",
			"const { loadConfigFromFile } = await import('vite'); await loadConfigFromFile({ command: 'serve', mode: 'development' }, 'vite.config.js', process.cwd(), 'silent'); process.exit(0)",
		],
		{
			cwd: frontendDirectory,
			encoding: "utf8",
			timeout: 10000,
		}
	)

	assert.equal(
		result.error,
		undefined,
		`${result.error?.message ?? ""}\n${result.stdout}\n${result.stderr}`
	)
	assert.equal(result.status, 0, result.stderr)
})
