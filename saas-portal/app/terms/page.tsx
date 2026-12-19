import { PageIntro } from "@/app/components/SiteContent"

export default function TermsPage() {
	return (
		<main>
			<PageIntro
				kicker="Terms"
				title="Terms for using a zHRMS workspace."
				description="These service terms describe the intended trial and customer responsibilities. They require legal review and a named contracting entity before production publication."
			/>
			<section className="content-section">
				<div className="container">
					<article className="content-card">
						<h3>Accounts and workspace access</h3>
						<p>
							Customers must provide accurate account information, verify their email address,
							protect their credentials and promptly remove access for people who no longer
							require it. Administrators are responsible for employee invitations and roles.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Customer data and configuration</h3>
						<p>
							Customers retain responsibility for the employee, payroll, attendance and ERP
							information they enter, including lawful collection, accuracy and access
							permissions. Each workspace is intended to be isolated from other customer
							workspaces.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Trial and subscription</h3>
						<p>
							The standard trial lasts 15 days beginning after workspace provisioning and
							health checks succeed. Trial duration may be adjusted by an authorized
							administrator. A trial expiration does not automatically delete customer data.
							Paid plans, pricing, payment terms and applicable taxes must be agreed separately.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Acceptable use and availability</h3>
						<p>
							Customers must not use the service unlawfully, interfere with other workspaces or
							attempt to bypass access controls. Availability, support commitments, backups,
							recovery objectives and security responsibilities must be defined in the final
							service agreement.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Contact and legal review</h3>
						<p>
							These terms are not a substitute for a signed customer agreement. Contact the
							service team to discuss terms before entering production employee or payroll
							information.
						</p>
					</article>
				</div>
			</section>
		</main>
	)
}
