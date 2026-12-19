import { NextRequest, NextResponse } from "next/server";

const endpoints = {
	admin: { method: "GET", path: "/api/method/hrms.api.saas_control.get_admin_overview" },
	contact: { method: "POST", path: "/api/method/hrms.api.saas_control.submit_contact_request" },
	login: { method: "POST", path: "/api/method/login" },
	logout: { method: "POST", path: "/api/method/logout" },
	register: { method: "POST", path: "/api/method/hrms.api.saas_control.register_customer" },
	reset: { method: "POST", path: "/api/method/hrms.api.saas_control.request_password_reset" },
	retry: { method: "POST", path: "/api/method/hrms.api.saas_control.retry_provisioning" },
	session: { method: "GET", path: "/api/method/frappe.auth.get_logged_user" },
	subscription: {
		method: "POST",
		path: "/api/method/hrms.api.saas_control.set_tenant_subscription",
	},
	verify: { method: "POST", path: "/api/method/hrms.api.saas_control.verify_customer_email" },
	workspace: { method: "GET", path: "/api/method/hrms.api.saas_control.get_customer_workspace" },
} as const;

type Action = keyof typeof endpoints;

function cookiesFrom(headers: Headers) {
	const extended = headers as Headers & { getSetCookie?: () => string[] };
	return (
		extended.getSetCookie?.() ??
		[headers.get("set-cookie")].filter((value): value is string => !!value)
	);
}

function getCookie(cookieHeader: string, name: string) {
	return cookieHeader
		.split(";")
		.map((part) => part.trim())
		.find((part) => part.startsWith(`${name}=`))
		?.slice(name.length + 1);
}

async function handle(request: NextRequest, actionValue: string) {
	const action = actionValue as Action;
	const endpoint = endpoints[action];
	if (!endpoint || endpoint.method !== request.method) {
		return NextResponse.json({ error: "Unsupported portal action." }, { status: 404 });
	}

	const controlUrl = process.env.FRAPPE_CONTROL_URL;
	const controlSite = process.env.SAAS_CONTROL_SITE;
	if (!controlUrl || !controlSite) {
		return NextResponse.json(
			{ error: "The SaaS control plane is not configured." },
			{ status: 503 },
		);
	}

	let cookie = request.headers.get("cookie") ?? "";
	const cookiesToSet: string[] = [];
	let csrfToken = getCookie(cookie, "csrf_token");
	if (request.method === "POST" && !csrfToken) {
		try {
			const preflight = await fetch(
				`${controlUrl.replace(/\/$/, "")}/api/method/frappe.auth.get_logged_user`,
				{ headers: { Host: controlSite, Cookie: cookie } },
			);
			cookiesToSet.push(...cookiesFrom(preflight.headers));
			cookie = mergeCookies(cookie, cookiesToSet);
			csrfToken = getCookie(cookie, "csrf_token");
		} catch {
			return NextResponse.json(
				{ error: "The control plane could not be reached." },
				{ status: 503 },
			);
		}
	}

	const headers: Record<string, string> = {
		Accept: "application/json",
		Cookie: cookie,
		Host: controlSite,
	};
	let body: string | undefined;
	if (request.method === "POST") {
		headers["X-Frappe-CSRF-Token"] = csrfToken ?? "";
		if (action === "login") {
			let input: { email?: string; password?: string };
			try {
				input = (await request.json()) as { email?: string; password?: string };
			} catch {
				return NextResponse.json(
					{ error: "The sign-in request is invalid." },
					{ status: 400 },
				);
			}
			const form = new URLSearchParams({
				usr: input.email ?? "",
				pwd: input.password ?? "",
			});
			headers["Content-Type"] = "application/x-www-form-urlencoded";
			body = form.toString();
		} else {
			headers["Content-Type"] = "application/json";
			body = await request.text();
		}
	}

	try {
		const upstream = await fetch(`${controlUrl.replace(/\/$/, "")}${endpoint.path}`, {
			method: endpoint.method,
			headers,
			body,
			cache: "no-store",
		});
		cookiesToSet.push(...cookiesFrom(upstream.headers));
		const text = await upstream.text();
		let payload: unknown;
		try {
			payload = text ? JSON.parse(text) : {};
		} catch {
			return NextResponse.json(
				{ error: "The control plane returned an invalid response." },
				{ status: 502 },
			);
		}
		const response = NextResponse.json(payload, { status: upstream.status });
		for (const setCookie of cookiesToSet) {
			response.headers.append("set-cookie", setCookie.replace(/;\s*Domain=[^;]+/i, ""));
		}
		return response;
	} catch {
		return NextResponse.json(
			{ error: "The control plane could not be reached." },
			{ status: 503 },
		);
	}
}

function mergeCookies(existing: string, setCookies: string[]) {
	const values = new Map<string, string>();
	for (const part of existing
		.split(";")
		.map((value) => value.trim())
		.filter(Boolean)) {
		const separator = part.indexOf("=");
		if (separator > 0) values.set(part.slice(0, separator), part.slice(separator + 1));
	}
	for (const cookie of setCookies) {
		const pair = cookie.split(";", 1)[0];
		const separator = pair.indexOf("=");
		if (separator > 0) values.set(pair.slice(0, separator), pair.slice(separator + 1));
	}
	return [...values].map(([key, value]) => `${key}=${value}`).join("; ");
}

export async function GET(request: NextRequest, context: { params: Promise<{ action: string }> }) {
	const { action } = await context.params;
	return handle(request, action);
}

export async function POST(
	request: NextRequest,
	context: { params: Promise<{ action: string }> },
) {
	const { action } = await context.params;
	return handle(request, action);
}
