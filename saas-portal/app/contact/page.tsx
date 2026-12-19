"use client"

import { PortalForm, TextAreaField, TextField } from "@/app/components/PortalForm"
import { PageIntro } from "@/app/components/SiteContent"

export default function ContactPage() {
	return (
		<main>
			<PageIntro
				kicker="Contact"
				title="Talk with the zHRMS team."
				description="Ask about HRMS, ERPNext, implementation or subscription options. A configured support mailbox is required to receive enquiries."
			/>
			<div className="container">
				<PortalForm
					action="contact"
					title="Send an enquiry"
					intro="Share a few details and we will route your message to the configured support address."
					submitLabel="Send enquiry"
					fields={
						<>
							<TextField name="name" label="Your name" autoComplete="name" />
							<TextField name="email" label="Work email" type="email" autoComplete="email" />
							<TextAreaField name="message" label="How can we help?" />
						</>
					}
					payload={(form) => ({
						name: form.get("name"),
						email: form.get("email"),
						message: form.get("message"),
					})}
				/>
			</div>
		</main>
	)
}
