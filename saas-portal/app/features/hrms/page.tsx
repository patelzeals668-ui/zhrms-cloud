import Link from "next/link"
import { PageIntro } from "@/app/components/SiteContent"

const features = [
	["Employee records", "Keep employee profiles, reporting relationships and company structure together."],
	["Leave and approvals", "Manage leave applications, approvers, balances and team requests."],
	["Shifts and attendance", "Coordinate shift requests, assignments and attendance workflows."],
	["Payroll operations", "Use India payroll and salary processing workflows within the HRMS workspace."],
]

export default function HrmsPage() {
	return (
		<main>
			<PageIntro
				kicker="Human resources"
				title="HR workflows that stay connected to your organization."
				description="Manage employee records and everyday HR processes with Frappe HRMS, extended with zHRMS attendance and employee tools."
			/>
			<section className="content-section">
				<div className="container two-column">
					{features.map(([title, description]) => (
						<article className="content-card" key={title}>
							<h3>{title}</h3>
							<p>{description}</p>
						</article>
					))}
				</div>
				<div className="container" style={{ marginTop: "2rem" }}>
					<Link className="button" href="/start-trial">Start a free trial</Link>
				</div>
			</section>
		</main>
	)
}
