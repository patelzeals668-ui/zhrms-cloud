"use client"

import Link from "next/link"
import { PortalForm, TextField } from "@/app/components/PortalForm"

export default function ForgotPasswordPage() {
	return (
		<main className="container">
			<PortalForm
				action="reset"
				title="Reset your password"
				intro="Enter your account email. If it is eligible, password-reset instructions will be sent."
				submitLabel="Send reset instructions"
				fields={<TextField name="email" label="Account email" type="email" autoComplete="email" />}
				payload={(form) => ({ email: form.get("email") })}
				footnote={
					<>
						<Link className="text-link" href="/signin">Return to sign in</Link>
					</>
				}
			/>
		</main>
	)
}
