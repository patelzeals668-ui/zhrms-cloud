"use client"

import { useState } from "react"
import type { FormEvent, ReactNode } from "react"
import { portalRequest, readMessage } from "@/app/lib/api"

type Props = {
	action: string
	title: string
	intro: string
	fields: ReactNode
	submitLabel: string
	payload: (form: FormData) => unknown
	onSuccess?: (result: unknown) => void
	footnote?: ReactNode
}

export function PortalForm({
	action,
	title,
	intro,
	fields,
	submitLabel,
	payload,
	onSuccess,
	footnote,
}: Props) {
	const [busy, setBusy] = useState(false)
	const [status, setStatus] = useState("")
	const [failed, setFailed] = useState(false)

	async function submit(event: FormEvent<HTMLFormElement>) {
		event.preventDefault()
		if (busy) return
		const formElement = event.currentTarget
		setBusy(true)
		setStatus("")
		setFailed(false)
		try {
			const result = await portalRequest(action, "POST", payload(new FormData(formElement)))
			setStatus(readMessage(result) || "Your request was completed.")
			onSuccess?.(result)
			if (!onSuccess) formElement.reset()
		} catch (error) {
			setFailed(true)
			setStatus(error instanceof Error ? error.message : "The request could not be completed.")
		} finally {
			setBusy(false)
		}
	}

	return (
		<div className="form-layout">
			<section className="form-card">
				<p className="eyebrow">zHRMS workspace</p>
				<h1>{title}</h1>
				<p className="form-intro">{intro}</p>
				<form className="form-fields" onSubmit={submit}>
					{fields}
					<button type="submit" disabled={busy}>
						{busy ? "Please wait..." : submitLabel}
					</button>
				</form>
				{status && (
					<p className={`form-status${failed ? " error" : ""}`} role="status">
						{status}
					</p>
				)}
				{footnote && <div className="form-footnote">{footnote}</div>}
			</section>
		</div>
	)
}

export function TextField({
	name,
	label,
	type = "text",
	required = true,
	autoComplete,
	minLength,
	maxLength,
	pattern,
}: {
	name: string
	label: string
	type?: string
	required?: boolean
	autoComplete?: string
	minLength?: number
	maxLength?: number
	pattern?: string
}) {
	return (
		<div className="field">
			<label htmlFor={name}>{label}</label>
			<input
				id={name}
				name={name}
				type={type}
				required={required}
				autoComplete={autoComplete}
				minLength={minLength}
				maxLength={maxLength}
				pattern={pattern}
			/>
		</div>
	)
}

export function TextAreaField({ name, label }: { name: string; label: string }) {
	return (
		<div className="field">
			<label htmlFor={name}>{label}</label>
			<textarea id={name} name={name} required maxLength={5000} />
		</div>
	)
}

