export async function portalRequest<T>(
	action: string,
	method: "GET" | "POST" = "GET",
	payload?: unknown,
): Promise<T> {
	const response = await fetch(`/api/portal/${action}`, {
		method,
		headers: method === "POST" ? { "Content-Type": "application/json" } : undefined,
		body: method === "POST" ? JSON.stringify(payload ?? {}) : undefined,
		cache: "no-store",
	});

	let data: Record<string, unknown>;
	try {
		data = (await response.json()) as Record<string, unknown>;
	} catch {
		throw new Error("The server returned an unreadable response.");
	}

	if (!response.ok) {
		throw new Error(readError(data));
	}

	return data as T;
}

export function readMessage(data: unknown) {
	if (!data || typeof data !== "object") return "";
	const message = (data as { message?: unknown }).message;
	if (typeof message === "string") return message;
	if (message && typeof message === "object") {
		const nested = (message as { message?: unknown }).message;
		return typeof nested === "string" ? nested : "";
	}
	return "";
}

function readError(data: Record<string, unknown>) {
	if (typeof data.error === "string") return data.error;
	if (typeof data.message === "string") return data.message;
	if (typeof data._server_messages === "string") {
		try {
			const messages = JSON.parse(data._server_messages) as Array<{ message?: string }>;
			const first = messages.find((item) => typeof item.message === "string");
			if (first?.message) return first.message;
		} catch {
			return "The request could not be completed.";
		}
	}
	return "The request could not be completed.";
}
