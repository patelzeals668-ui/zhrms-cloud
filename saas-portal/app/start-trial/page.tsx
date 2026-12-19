"use client"

import Link from "next/link"
import { PortalForm, TextField } from "@/app/components/PortalForm"

export default function StartTrialPage() {
	return (
		<main className="container">
			<PortalForm
				action="register"
				title="Create your company workspace"
				intro="Verify your email first. Workspace provisioning starts after verification, and the 15-day trial begins when setup succeeds."
				submitLabel="Send verification email"
				fields={
					<>
						<TextField name="first_name" label="First name" autoComplete="given-name" />
						<TextField
							name="last_name"
							label="Last name"
							required={false}
							autoComplete="family-name"
						/>
						<TextField name="email" label="Work email" type="email" autoComplete="email" />
						<TextField name="company_name" label="Company name" autoComplete="organization" />
						<TextField
							name="workspace"
							label="Workspace name"
							minLength={3}
							maxLength={32}
							pattern="[a-z0-9]([a-z0-9-]{1,30}[a-z0-9])"
							autoComplete="off"
						/>
						<p className="form-footnote">
							Use lowercase letters, numbers and single hyphens. Your workspace domain will be
							assigned after validation.
						</p>
					</>
				}
				payload={(form) => ({
					first_name: form.get("first_name"),
					last_name: form.get("last_name"),
					email: form.get("email"),
					company_name: form.get("company_name"),
					workspace: form.get("workspace"),
				})}
				footnote={
					<>
						Already have an account? <Link className="text-link" href="/signin">Sign in</Link>.
					</>
				}
			/>
		</main>
	)
}
