"use client"

import Link from "next/link"
import { PortalForm, TextField } from "@/app/components/PortalForm"

export function VerifyForm({ email, token }: { email: string; token: string }) {
	return (
		<main className="container">
			<PortalForm
				action="verify"
				title="Verify your email"
				intro="Choose a password for your zHRMS account. Your workspace will be provisioned after verification."
				submitLabel="Verify and continue"
				fields={
					<>
						<TextField
							name="password"
							label="Password"
							type="password"
							minLength={12}
							autoComplete="new-password"
						/>
						<TextField
							name="confirm_password"
							label="Confirm password"
							type="password"
							minLength={12}
							autoComplete="new-password"
						/>
					</>
				}
				payload={(form) => {
					const password = String(form.get("password") ?? "")
					const confirmation = String(form.get("confirm_password") ?? "")
					if (password !== confirmation) {
						throw new Error("Passwords do not match.")
					}
					return { email, token, password }
				}}
				footnote={
					<>
						<Link className="text-link" href="/signin">Already verified? Sign in</Link>
					</>
				}
			/>
		</main>
	)
}
