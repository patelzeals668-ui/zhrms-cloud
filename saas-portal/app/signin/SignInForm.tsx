"use client"

import Link from "next/link"
import { useRouter } from "next/navigation"
import { useState } from "react"
import type { FormEvent } from "react"
import { portalRequest } from "@/app/lib/api"

export function SignInForm() {
	const router = useRouter()
	const [error, setError] = useState("")
	const [busy, setBusy] = useState(false)

	async function submit(event: FormEvent<HTMLFormElement>) {
		event.preventDefault()
		if (busy) return
		const form = new FormData(event.currentTarget)
		setBusy(true)
		setError("")
		try {
			await portalRequest("login", "POST", {
				email: form.get("email"),
				password: form.get("password"),
			})
			router.push("/workspace")
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "Sign in failed.")
		} finally {
			setBusy(false)
		}
	}

	return (
		<main className="container">
			<div className="form-layout">
				<section className="form-card">
					<p className="eyebrow">Customer account</p>
					<h1>Sign in</h1>
					<p className="form-intro">Sign in to view your workspace provisioning and trial status.</p>
					<form className="form-fields" onSubmit={submit}>
						<div className="field">
							<label htmlFor="email">Email</label>
							<input id="email" name="email" type="email" autoComplete="email" required />
						</div>
						<div className="field">
							<label htmlFor="password">Password</label>
							<input
								id="password"
								name="password"
								type="password"
								autoComplete="current-password"
								required
							/>
						</div>
						<button type="submit" disabled={busy}>{busy ? "Signing in..." : "Sign in"}</button>
					</form>
					{error && <p className="form-status error" role="alert">{error}</p>}
					<p className="form-footnote">
						<Link className="text-link" href="/forgot-password">Forgot your password?</Link>
					</p>
				</section>
			</div>
		</main>
	)
}

export function WorkspacePanel() {
	const [status, setStatus] = useState("")
	const [error, setError] = useState("")
	const [workspace, setWorkspace] = useState<{
		domain: string
		provisioning_status: string
		subscription_status: string
		trial_expires_on?: string
	} | null>(null)

	async function loadWorkspace() {
		setError("")
		setStatus("Loading workspace...")
		try {
			const result = await portalRequest<{
				message: {
					domain: string
					provisioning_status: string
					subscription_status: string
					trial_expires_on?: string
				}
			}>("workspace")
			setWorkspace(result.message)
			setStatus("")
		} catch (reason) {
			setStatus("")
			setError(reason instanceof Error ? reason.message : "Workspace details could not be loaded.")
		}
	}

	return (
		<main className="container admin-section">
			<div>
				<p className="eyebrow">Customer workspace</p>
				<h1>Workspace status</h1>
				<p className="lede">View live provisioning and trial data for your account.</p>
			</div>
			{!workspace && <button className="button" onClick={loadWorkspace}>Load workspace</button>}
			{status && <p role="status">{status}</p>}
			{error && <p className="form-status error" role="alert">{error}</p>}
			{workspace && (
				<section className="data-card">
					<h2>{workspace.domain}</h2>
					<p>Provisioning: <span className="status-pill">{workspace.provisioning_status}</span></p>
					<p>Subscription: <span className="status-pill">{workspace.subscription_status}</span></p>
					{workspace.trial_expires_on && <p>Trial ends: {workspace.trial_expires_on}</p>}
					{workspace.provisioning_status === "Active" && (
						<a className="button" href={`https://${workspace.domain}`}>Open company workspace</a>
					)}
					{workspace.provisioning_status !== "Active" && (
						<p className="form-footnote">
							Your workspace link is available after provisioning and health checks complete.
						</p>
					)}
				</section>
			)}
		</main>
	)
}

export function SignOutButton() {
	const router = useRouter()
	const [error, setError] = useState("")
	async function signOut() {
		try {
			await portalRequest("logout", "POST", {})
			router.push("/signin")
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "Sign out failed.")
		}
	}
	return (
		<div>
			<button className="button secondary" onClick={signOut}>Sign out</button>
			{error && <p className="form-status error" role="alert">{error}</p>}
		</div>
	)
}
